import { createRouter, createWebHistory } from 'vue-router'

import DashboardView from '../views/DashboardView.vue'
import DatasetsView from '../views/DatasetsView.vue'
import ModelsView from '../views/ModelsView.vue'
import PredictionsView from '../views/PredictionsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: DashboardView },
    { path: '/datasets', name: 'datasets', component: DatasetsView },
    { path: '/models', name: 'models', component: ModelsView },
    { path: '/predictions', name: 'predictions', component: PredictionsView },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

export default router
