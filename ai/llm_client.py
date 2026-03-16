# ai/llm_client.py
import time
import json
import re
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.exceptions import OutputParserException

from schemas.base import AnswerSchema, GeneratedQuestionSchema
from config import settings
from utils.logger import logger
from utils.exceptions import LLMServiceError

# 导入 ValidationError (兼容 Pydantic v1 和 v2)
try:
    from pydantic import ValidationError
except ImportError:
    # Pydantic v1 使用 ValidationError
    try:
        from pydantic import ValidationError as PydanticValidationError
        ValidationError = PydanticValidationError
    except ImportError:
        # 如果都导入失败，使用 ValueError 作为后备
        ValidationError = ValueError


class LLMClient:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
            temperature=settings.LLM_TEMPERATURE,
            timeout=settings.LLM_TIMEOUT,
        )
        self.max_retries = settings.LLM_MAX_RETRIES

    def analyze(self, question: str, correct: str, student: str) -> dict:
        """
        分析错题
        
        Args:
            question: 题目内容
            correct: 正确答案
            student: 学生答案
            
        Returns:
            分析结果字典，包含 knowledge_point, error_type, analysis, confidence
            
        Raises:
            LLMServiceError: LLM服务调用失败
        """
        parser = JsonOutputParser(pydantic_object=AnswerSchema)

        prompt = PromptTemplate(
            input_variables=["question", "correct", "student"],
            partial_variables={
                "format_instructions": parser.get_format_instructions()
            },
            template="""
你是一个耐心的教学老师，也同时是一个教育错因分析能手。

题目：{question}
正确答案：{correct}
学生答案：{student}

请仔细分析学生的错误，输出以下字段：
1. knowledge_point: 错在哪个知识点（不超过100字符）
2. error_type: 为什么错（不超过50字符）
3. analysis: 人能看懂的详细解释
4. confidence: 模型对诊断的确信度（0到1之间的浮点数）

输出格式要求：
5. analysis_detail: a JSON object with:
   - main_cause: {{tag, detail, confidence, evidence}}
   - secondary_causes: [{{tag, detail, confidence, evidence}}]
   - layers: {{concept: [], method: [], step: [], bias: []}}
   - interventions: [{{type, detail, target_tag}}]
   - trace: {{trend, note}}

Constraints:
- error_type must equal analysis_detail.main_cause.tag
- tag must be one of: CONCEPT_MISSING, CONCEPT_CONFUSION, CONCEPT_BOUNDARY, METHOD_MISMATCH, STRATEGY_LACK, STEP_OMISSION, CALC_ERROR, TRANSFORM_ERROR, LOGIC_ERROR, MISREAD_CONDITION, SYMBOL_MISUSE, NEGATIVE_TRANSFER, PATTERN_OVERFIT, EXPRESSION_UNCLEAR, ANSWER_FORMAT
- evidence items should be short phrases from the question or student answer

{format_instructions}
"""
        )

        chain = prompt | self.llm | parser
        
        # 重试机制
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.info(f"开始分析错题 (尝试 {attempt + 1}/{self.max_retries})")
                start_time = time.time()
                
                result = chain.invoke({
                    "question": question,
                    "correct": correct,
                    "student": student
                })
                
                elapsed_time = time.time() - start_time
                logger.info(f"错题分析完成，耗时 {elapsed_time:.2f} 秒")
                
                # 验证结果
                self._normalize_result(result)
                self._validate_result(result)
                return result
                
            except OutputParserException as e:
                logger.warning(f"LLM输出解析失败 (尝试 {attempt + 1}/{self.max_retries}): {str(e)}")
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(1 * (attempt + 1))  # 指数退避
                else:
                    raise LLMServiceError(f"LLM输出解析失败，请检查模型输出格式: {str(e)}")
                    
            except Exception as e:
                logger.error(f"LLM服务调用失败 (尝试 {attempt + 1}/{self.max_retries}): {str(e)}")
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(1 * (attempt + 1))  # 指数退避
                else:
                    raise LLMServiceError(f"LLM服务调用失败，已重试 {self.max_retries} 次: {str(e)}")
        
        # 如果所有重试都失败
        raise LLMServiceError(f"LLM服务调用失败，已重试 {self.max_retries} 次")
    
    def _normalize_result(self, result: dict) -> None:
        detail = result.get("analysis_detail")
        if isinstance(detail, dict):
            main_cause = detail.get("main_cause") or {}
            tag = main_cause.get("tag")
            if tag:
                result["error_type"] = tag

    def _validate_result(self, result: dict) -> None:
        """验证分析结果的完整性"""
        required_fields = ["knowledge_point", "error_type", "analysis", "confidence", "analysis_detail"]
        for field in required_fields:
            if field not in result:
                raise ValueError(f"分析结果缺少必需字段: {field}")
        
        # 验证confidence范围
        confidence = result.get("confidence")
        if confidence is not None:
            if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 1):
                logger.warning(f"confidence值异常: {confidence}，将调整为有效范围")
                result["confidence"] = max(0.0, min(1.0, float(confidence)))

    def generate_question(
        self,
        reference_question: str,
        knowledge_point: str,
        difficulty: str,
        count: int = 1
    ) -> list[dict]:
        """
        生成相似题目
        
        Args:
            reference_question: 参考题目（用于生成相似题目）
            knowledge_point: 知识点
            difficulty: 难度等级（easy/medium/hard）
            count: 生成题目数量
            
        Returns:
            生成的题目列表，每个题目包含 question, knowledge_point, difficulty
            
        Raises:
            LLMServiceError: LLM服务调用失败
        """
        
        # 根据难度描述生成提示
        difficulty_descriptions = {
            "easy": "简单题，适合基础掌握的学生",
            "medium": "中等题，适合有一定基础的学生",
            "hard": "难题，适合掌握较好的学生"
        }
        difficulty_desc = difficulty_descriptions.get(difficulty, "中等难度")
        
        prompt = PromptTemplate(
            input_variables=["reference_question", "knowledge_point", "difficulty", "difficulty_desc", "count"],
            template="""
你是一个专业的题目生成专家，擅长根据参考题目生成相似但不同的新题目。

参考题目：{reference_question}
知识点：{knowledge_point}
难度要求：{difficulty}（{difficulty_desc}）
生成数量：{count}道题目

请生成 {count} 道与参考题目相似但不同的新题目，要求：
1. 题目内容要与参考题目在知识点上相关，但表达方式要不同
2. 难度要符合 {difficulty} 等级的要求
3. 题目要有教育价值，能够帮助学生练习该知识点
4. 每道题目都要清晰明确，符合教学规范

请严格按照以下JSON格式输出：
- 如果生成1道题目，输出单个JSON对象
- 如果生成多道题目，输出一个JSON数组，包含多个对象

每个题目对象必须包含以下字段：
- question: 题目内容（字符串）
- knowledge_point: 知识点（字符串，必须是 "{knowledge_point}"）
- difficulty: 难度等级（字符串，必须是 "{difficulty}"）

示例格式（单题）：
{{
  "question": "题目内容",
  "knowledge_point": "{knowledge_point}",
  "difficulty": "{difficulty}"
}}

示例格式（多题）：
[
  {{"question": "题目1", "knowledge_point": "{knowledge_point}", "difficulty": "{difficulty}"}},
  {{"question": "题目2", "knowledge_point": "{knowledge_point}", "difficulty": "{difficulty}"}}
]

请直接输出JSON，不要包含任何其他文字说明。
"""
        )
        
        chain = prompt | self.llm
        
        # 重试机制
        for attempt in range(self.max_retries):
            try:
                logger.info(
                    f"开始生成题目 (尝试 {attempt + 1}/{self.max_retries}) - "
                    f"知识点: {knowledge_point}, 难度: {difficulty}, 数量: {count}"
                )
                start_time = time.time()
                
                response = chain.invoke({
                    "reference_question": reference_question,
                    "knowledge_point": knowledge_point,
                    "difficulty": difficulty,
                    "difficulty_desc": difficulty_desc,
                    "count": count
                })
                
                # 提取文本内容
                if hasattr(response, 'content'):
                    content = response.content
                else:
                    content = str(response)
                
                # 清理内容，提取JSON部分
                content = content.strip()
                # 移除可能的markdown代码块标记
                if content.startswith("```json"):
                    content = content[7:]
                elif content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()
                
                # 解析JSON
                try:
                    result = json.loads(content)
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON解析失败，尝试修复: {str(e)}")
                    # 尝试提取JSON部分
                    json_match = re.search(r'(\[.*\]|\{.*\})', content, re.DOTALL)
                    if json_match:
                        result = json.loads(json_match.group(1))
                    else:
                        raise
                
                elapsed_time = time.time() - start_time
                
                # 处理单个题目或题目列表
                if isinstance(result, dict):
                    questions = [result]
                elif isinstance(result, list):
                    questions = result
                else:
                    raise ValueError(f"无法识别的返回格式: {type(result)}")
                
                # 验证和规范化每个题目
                validated_questions = []
                for q in questions:
                    try:
                        # 使用Pydantic验证
                        validated = GeneratedQuestionSchema(**q)
                        # 确保知识点和难度正确
                        q_dict = {
                            "question": validated.question,
                            "knowledge_point": knowledge_point,  # 使用提供的知识点
                            "difficulty": difficulty.lower()  # 使用提供的难度
                        }
                        validated_questions.append(q_dict)
                    except ValidationError as e:
                        logger.warning(f"题目验证失败，跳过该题目: {str(e)}")
                        continue
                
                if not validated_questions:
                    raise ValueError("没有成功验证的题目")
                
                logger.info(f"成功生成 {len(validated_questions)} 道题目，耗时 {elapsed_time:.2f} 秒")
                return validated_questions
                
            except (OutputParserException, json.JSONDecodeError, ValueError) as e:
                logger.warning(f"LLM输出解析失败 (尝试 {attempt + 1}/{self.max_retries}): {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    raise LLMServiceError(f"LLM输出解析失败，请检查模型输出格式: {str(e)}")
                    
            except Exception as e:
                logger.error(f"生成题目失败 (尝试 {attempt + 1}/{self.max_retries}): {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    raise LLMServiceError(f"生成题目失败，已重试 {self.max_retries} 次: {str(e)}")
        
        raise LLMServiceError(f"生成题目失败，已重试 {self.max_retries} 次")
