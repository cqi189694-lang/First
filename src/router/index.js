import { createRouter, createWebHistory } from 'vue-router'
// 组件懒加载，减少初始加载时间
const MistakeList = () => import('@/views/MistakeList.vue')
const MistakeDetail = () => import('@/views/MistakeDetail.vue')
const Analysis = () => import('@/views/Analysis.vue')
const Practice = () => import('@/views/Practice.vue')
const Profile = () => import('@/views/Profile.vue')
const StudentManage = () => import('@/views/StudentManage.vue')
const TagManage = () => import('@/views/TagManage.vue')
const Login = () => import('@/views/Login.vue')
const Register = () => import('@/views/Register.vue')

const routes = [
  {
    path: '/',
    redirect: '/analysis'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresAuth: false }
  },
  {
    path: '/mistakes',
    name: 'MistakeList',
    component: MistakeList,
    meta: { requiresAuth: true }
  },
  {
    path: '/mistakes/:id',
    name: 'MistakeDetail',
    component: MistakeDetail,
    meta: { requiresAuth: true }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: Analysis,
    meta: { requiresAuth: true }
  },
  {
    path: '/practice',
    name: 'Practice',
    component: Practice,
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: { requiresAuth: true }
  },
  {
    path: '/students',
    name: 'StudentManage',
    component: StudentManage,
    meta: { requiresAuth: true }
  },
  {
    path: '/tags',
    name: 'TagManage',
    component: TagManage,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth === false) {
    if (token && to.path === '/login') {
      return next('/analysis')
    }
    return next()
  }
  if (!token) {
    return next('/login')
  }
  return next()
})

export default router

