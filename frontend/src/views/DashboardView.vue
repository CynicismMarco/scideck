<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { fetchSummary } from '../api'

const loading = ref(false)
const summary = ref(null)

const stats = computed(() => {
  const data = summary.value
  if (!data) return []
  return [
    { label: '数据集', value: data.datasets, hint: '已登记的实验数据' },
    { label: '模型', value: data.models, hint: data.ml_service_online ? 'ML 服务在线' : 'ML 服务离线' },
    { label: '预测次数', value: data.predictions, hint: '累计调用' },
    { label: '成功率', value: `${(data.success_rate * 100).toFixed(1)}%`, hint: '成功预测占比' },
  ]
})

const recent = computed(() => (summary.value ? summary.value.recent_predictions : []))

function formatTime(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function outputText(row) {
  if (!row.output) return row.error || '-'
  const value = row.output.prediction
  return value === undefined ? JSON.stringify(row.output) : String(value)
}

async function load() {
  loading.value = true
  try {
    summary.value = await fetchSummary()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message || '加载仪表盘失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div v-loading="loading" class="page">
    <div class="stat-grid">
      <div v-for="item in stats" :key="item.label" class="stat-card">
        <div class="label">{{ item.label }}</div>
        <div class="value">{{ item.value }}</div>
        <div class="hint">{{ item.hint }}</div>
      </div>
    </div>

    <el-card shadow="never">
      <template #header>
        <div class="page-actions">
          <span>最近预测</span>
          <el-button text @click="load">刷新</el-button>
        </div>
      </template>

      <el-table :data="recent" empty-text="还没有预测记录">
        <el-table-column prop="model_name" label="模型" min-width="140" />
        <el-table-column prop="model_version" label="版本" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" effect="plain">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="结果" min-width="160">
          <template #default="{ row }">{{ outputText(row) }}</template>
        </el-table-column>
        <el-table-column label="时间" min-width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>
