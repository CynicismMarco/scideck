<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { createDataset, deleteDataset, fetchDatasets } from '../api'

const loading = ref(false)
const datasets = ref([])
const dialogVisible = ref(false)
const submitting = ref(false)

const form = reactive({
  name: '',
  description: '',
  columnsText: '[\n  {"name": "temperature", "type": "number"},\n  {"name": "time", "type": "number"}\n]',
  recordsText: '[\n  {"temperature": 100, "time": 10}\n]',
})

function formatTime(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

async function load() {
  loading.value = true
  try {
    datasets.value = await fetchDatasets()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message || '加载数据集失败')
  } finally {
    loading.value = false
  }
}

function openDialog() {
  dialogVisible.value = true
}

function parseJsonArray(text, label) {
  let value
  try {
    value = JSON.parse(text)
  } catch (error) {
    throw new Error(`${label} 不是合法 JSON`)
  }
  if (!Array.isArray(value)) {
    throw new Error(`${label} 必须是数组`)
  }
  return value
}

async function submit() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写数据集名称')
    return
  }

  submitting.value = true
  try {
    const payload = {
      name: form.name.trim(),
      description: form.description,
      columns: parseJsonArray(form.columnsText, '字段定义'),
      records: parseJsonArray(form.recordsText, '记录'),
    }
    await createDataset(payload)
    ElMessage.success('数据集已创建')
    dialogVisible.value = false
    form.name = ''
    form.description = ''
    await load()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message || '创建数据集失败')
  } finally {
    submitting.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(`确定删除数据集「${row.name}」？`, '删除确认', {
      type: 'warning',
    })
    await deleteDataset(row.id)
    ElMessage.success('数据集已删除')
    await load()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || error.message || '删除数据集失败')
    }
  }
}

onMounted(load)
</script>

<template>
  <div v-loading="loading" class="page">
    <div class="page-actions">
      <span class="muted">共 {{ datasets.length }} 个数据集</span>
      <div>
        <el-button @click="load">刷新</el-button>
        <el-button type="primary" @click="openDialog">新建数据集</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="datasets" empty-text="还没有数据集">
        <el-table-column prop="name" label="名称" min-width="160" />
        <el-table-column prop="description" label="描述" min-width="220" show-overflow-tooltip />
        <el-table-column label="字段数" width="90">
          <template #default="{ row }">{{ row.columns.length }}</template>
        </el-table-column>
        <el-table-column prop="record_count" label="记录数" width="90" />
        <el-table-column label="创建时间" min-width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button type="danger" text @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新建数据集" width="640px">
      <el-form label-width="90px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例如：工艺实验批次" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="字段定义">
          <el-input v-model="form.columnsText" type="textarea" :rows="6" />
        </el-form-item>
        <el-form-item label="记录">
          <el-input v-model="form.recordsText" type="textarea" :rows="6" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submit">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>
