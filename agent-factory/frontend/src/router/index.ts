import { createRouter, createWebHistory } from 'vue-router';
import Dashboard from '@/views/Dashboard.vue';
import CreateAgent from '@/views/CreateAgent.vue';
import Templates from '@/views/Templates.vue';

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
  },
  {
    path: '/create',
    name: 'CreateAgent',
    component: CreateAgent,
  },
  {
    path: '/templates',
    name: 'Templates',
    component: Templates,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;