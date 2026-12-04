<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const pageMeta = {
  '/': { title: '仪表盘', subtitle: '数据集、模型与预测概览' },
  '/datasets': { title: '数据集', subtitle: '登记实验数据与字段结构' },
  '/models': { title: '模型目录', subtitle: '来自 ML 服务的可用模型' },
  '/predictions': { title: '在线预测', subtitle: '调用模型并保存预测历史' },
}

const activePath = computed(() => route.path)
const meta = computed(() => pageMeta[route.path] || pageMeta['/'])
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">S</div>
        <div>
          <h1>SciDeck</h1>
          <p>科研数据与模型工作台</p>
        </div>
      </div>

      <el-menu :default-active="activePath" router class="nav-menu">
        <el-menu-item index="/">仪表盘</el-menu-item>
        <el-menu-item index="/datasets">数据集</el-menu-item>
        <el-menu-item index="/models">模型目录</el-menu-item>
        <el-menu-item index="/predictions">在线预测</el-menu-item>
      </el-menu>

      <div class="sidebar-footer">Apache-2.0 · v0.1.0</div>
    </aside>

    <main class="main-panel">
      <header class="topbar">
        <div>
          <h2>{{ meta.title }}</h2>
          <p>{{ meta.subtitle }}</p>
        </div>
        <el-tag type="success" effect="plain">SQLite · Demo</el-tag>
      </header>

      <section class="content">
        <router-view />
      </section>
    </main>
  </div>
</template>
