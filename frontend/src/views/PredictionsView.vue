<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { fetchModels, fetchPredictions, runPrediction } from '../api'

const route = useRoute()
const loading = ref(false)
const submitting = ref(false)
const models = ref([])
const history = ref([])
const result = ref(null)

const form = reactive({
  modelName: '',
  inputText: '{\n  "temperature": 100,\n  "time": 10\n}',
})

const selectedModel = computed(() =>
  models.value.find((model) => model.name === form.modelName)
)

const resultText = computed(() =>
  result.value ? JSON.stringify(result.value.output || result.value, null, 2) : ''
)

function formatTime(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

async function load() {
  loading.value = true
  try {
    models.value = await fetchModels()
    const requested = route.query.model
    if (requested && models.value.some((model) => model.name === requested)) {
      form.modelName = requested
    } else if (models.value.length) {
      form.modelName = models.value[0].name
    }
    history.value = await fetchPredictions()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message || '加载预测数据失败')
  } finally {
    loading.value = false
  }
}

function parseInput() {
  let value
  try {
    value = JSON.parse(form.inputText)
  } catch (error) {
    throw new Error('输入必须是合法 JSON')
  }
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new Error('输入必须是 JSON 对象')
  }
  return value
}

async function submit() {
  if (!form.modelName) {
    ElMessage.warning('请选择模型')
    return
  }

  submitting.value = true
  try {
    result.value = await runPrediction({
      model_name: form.modelName,
      version: selectedModel.value ? selectedModel.value.version : undefined,
      input: parseInput(),
    })
    ElMessage.success(result.value.status === 'success' ? '预测完成' : '预测失败，已记录')
    history.value = await fetchPredictions()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message || '预测失败')
  } finally {
    submitting.value = false
  }
}

onMounted(load)
</script>

<template>
  <div v-loading="loading" class="page">
    <el-card shadow="never">
      <template #header>发起预测</template>
      <el-form label-width="90px">
        <el-form-item label="模型">
          <el-select v-model="form.modelName" placeholder="选择模型" style="width: 280px">
            <el-option
              v-for="model in models"
              :key="`${model.name}-${model.version}`"
              :label="`${model.name} @ ${model.version}`"
              :value="model.name"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-if="selectedModel" label="输入特征">
          <el-tag
            v-for="feature in selectedModel.features"
            :key="feature"
            size="small"
            effect="plain"
            style="margin-right: 6px"
          >
            {{ feature }}
          </el-tag>
        </el-form-item>
        <el-form-item label="输入 JSON">
          <el-input v-model="form.inputText" type="textarea" :rows="8" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="submit">执行预测</el-button>
          <el-button @click="load">刷新历史</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="result" shadow="never">
      <template #header>
        <div class="page-actions">
          <span>预测结果</span>
          <el-tag :type="result.status === 'success' ? 'success' : 'danger'" effect="plain">
            {{ result.status }}
          </el-tag>
        </div>
      </template>
      <div class="result-box">{{ resultText }}</div>
    </el-card>

    <el-card shadow="never">
      <template #header>预测历史</template>
      <el-table :data="history" empty-text="还没有预测记录">
        <el-table-column prop="model_name" label="模型" min-width="140" />
        <el-table-column prop="model_version" label="版本" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" effect="plain">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="输入" min-width="200">
          <template #default="{ row }">{{ JSON.stringify(row.input) }}</template>
        </el-table-column>
        <el-table-column label="输出" min-width="160">
          <template #default="{ row }">
            {{ row.output ? JSON.stringify(row.output) : row.error }}
          </template>
        </el-table-column>
        <el-table-column label="时间" min-width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>
