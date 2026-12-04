<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { fetchModels } from '../api'

const router = useRouter()
const loading = ref(false)
const models = ref([])
const errorMessage = ref('')

async function load() {
  loading.value = true
  errorMessage.value = ''
  try {
    models.value = await fetchModels()
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || error.message || '加载模型失败'
    ElMessage.error(errorMessage.value)
  } finally {
    loading.value = false
  }
}

function goPredict(model) {
  router.push({
    path: '/predictions',
    query: { model: model.name, version: model.version },
  })
}

onMounted(load)
</script>

<template>
  <div v-loading="loading" class="page">
    <div class="page-actions">
      <span class="muted">模型由 ML 服务从 JSON 定义加载</span>
      <el-button @click="load">刷新</el-button>
    </div>

    <el-alert
      v-if="errorMessage"
      :title="errorMessage"
      type="error"
      show-icon
      :closable="false"
    />

    <div v-if="models.length" class="card-grid">
      <el-card v-for="model in models" :key="`${model.name}-${model.version}`" shadow="never">
        <div class="model-card">
          <h3>{{ model.name }}</h3>
          <div class="meta">版本 {{ model.version }} · {{ model.task }}</div>
          <p class="muted">{{ model.description || '暂无描述' }}</p>
          <div class="features">
            <el-tag v-for="feature in model.features" :key="feature" size="small" effect="plain">
              {{ feature }}
            </el-tag>
          </div>
          <el-button type="primary" plain @click="goPredict(model)">使用该模型预测</el-button>
        </div>
      </el-card>
    </div>

    <el-empty v-else-if="!errorMessage" description="模型目录为空" />
  </div>
</template>
