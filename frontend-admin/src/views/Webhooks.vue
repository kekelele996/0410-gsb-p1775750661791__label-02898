<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Webhook 渠道管理</h1>
      <button
        @click="showCreateModal = true"
        class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
      >
        + 添加 Webhook
      </button>
    </div>

    <!-- Webhook 列表 -->
    <div class="bg-white rounded-lg shadow overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-gray-500">
        <div class="animate-spin inline-block w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full"></div>
        <p class="mt-2">加载中...</p>
      </div>

      <div v-else-if="channels.length === 0" class="p-8 text-center text-gray-500">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
        </svg>
        <p class="mt-2">暂无 Webhook 渠道</p>
        <p class="text-sm">添加 Webhook 后，预警触发时会自动发送 HTTP 通知</p>
      </div>

      <table v-else class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">名称</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">URL</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">方法</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">状态</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">操作</th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-for="channel in channels" :key="channel.id" class="hover:bg-gray-50">
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="text-sm font-medium text-gray-900">{{ channel.name }}</div>
              <div v-if="channel.description" class="text-sm text-gray-500">{{ channel.description }}</div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="text-sm text-gray-900 truncate max-w-xs" :title="channel.url">{{ channel.url }}</div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-gray-100 text-gray-800">
                {{ channel.method }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span
                :class="[
                  'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                  channel.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                ]"
              >
                {{ channel.status === 'active' ? '启用' : '禁用' }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium space-x-2">
              <button
                @click="testChannel(channel)"
                class="text-blue-600 hover:text-blue-900"
                :disabled="testingId === channel.id"
              >
                {{ testingId === channel.id ? '测试中...' : '测试' }}
              </button>
              <button @click="viewLogs(channel)" class="text-gray-600 hover:text-gray-900">日志</button>
              <button @click="editChannel(channel)" class="text-indigo-600 hover:text-indigo-900">编辑</button>
              <button @click="deleteChannel(channel)" class="text-red-600 hover:text-red-900">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 创建/编辑模态框 -->
    <div v-if="showCreateModal || showEditModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-xl max-w-lg w-full mx-4">
        <div class="px-6 py-4 border-b border-gray-200">
          <h3 class="text-lg font-medium text-gray-900">{{ showEditModal ? '编辑 Webhook' : '添加 Webhook' }}</h3>
        </div>
        <div class="px-6 py-4 space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700">名称 *</label>
            <input
              v-model="form.name"
              type="text"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              placeholder="例如：钉钉机器人"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">回调 URL *</label>
            <input
              v-model="form.url"
              type="url"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              placeholder="https://oapi.dingtalk.com/robot/send?access_token=xxx"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">请求方法</label>
            <select
              v-model="form.method"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            >
              <option value="POST">POST</option>
              <option value="GET">GET</option>
              <option value="PUT">PUT</option>
              <option value="PATCH">PATCH</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">自定义 Headers (JSON)</label>
            <textarea
              v-model="headersText"
              rows="3"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 font-mono text-sm"
              placeholder='{"Content-Type": "application/json"}'
            ></textarea>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Secret (用于签名)</label>
            <input
              v-model="form.secret"
              type="text"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              placeholder="可选，用于 HMAC-SHA256 签名"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">描述</label>
            <input
              v-model="form.description"
              type="text"
              class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              placeholder="可选"
            />
          </div>
          <div class="flex items-center">
            <input
              v-model="form.status"
              type="checkbox"
              true-value="active"
              false-value="disabled"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <label class="ml-2 block text-sm text-gray-900">启用</label>
          </div>
        </div>
        <div class="px-6 py-4 border-t border-gray-200 flex justify-end space-x-3">
          <button
            @click="closeModal"
            class="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            取消
          </button>
          <button
            @click="saveChannel"
            :disabled="saving"
            class="px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
          >
            {{ saving ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 日志模态框 -->
    <div v-if="showLogsModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-xl max-w-3xl w-full mx-4 max-h-[80vh] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
          <h3 class="text-lg font-medium text-gray-900">推送日志 - {{ selectedChannel?.name }}</h3>
          <button @click="showLogsModal = false" class="text-gray-400 hover:text-gray-600">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="flex-1 overflow-auto p-6">
          <div v-if="logsLoading" class="text-center py-8">
            <div class="animate-spin inline-block w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full"></div>
          </div>
          <div v-else-if="logs.length === 0" class="text-center py-8 text-gray-500">
            暂无推送记录
          </div>
          <div v-else class="space-y-4">
            <div v-for="log in logs" :key="log.id" class="border rounded-lg p-4" :class="log.success ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'">
              <div class="flex justify-between items-start">
                <div>
                  <span :class="['px-2 py-1 text-xs rounded-full', log.success ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800']">
                    {{ log.success ? '成功' : '失败' }}
                  </span>
                  <span class="ml-2 text-sm text-gray-500">{{ formatDate(log.created_at) }}</span>
                </div>
                <span v-if="log.response_status" class="text-sm text-gray-600">HTTP {{ log.response_status }}</span>
              </div>
              <div class="mt-2">
                <div class="text-sm font-medium text-gray-700">Payload:</div>
                <pre class="mt-1 text-xs bg-white p-2 rounded border overflow-x-auto">{{ JSON.stringify(log.payload, null, 2) }}</pre>
              </div>
              <div v-if="log.error_message" class="mt-2 text-sm text-red-600">
                错误: {{ log.error_message }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 测试结果提示 -->
    <div v-if="testResult" class="fixed bottom-4 right-4 px-6 py-4 rounded-lg shadow-lg" :class="testResult.success ? 'bg-green-500 text-white' : 'bg-red-500 text-white'">
      <div class="font-medium">{{ testResult.success ? '测试成功' : '测试失败' }}</div>
      <div v-if="testResult.error" class="text-sm mt-1">{{ testResult.error }}</div>
      <div v-else-if="testResult.response" class="text-sm mt-1 max-w-xs truncate">{{ testResult.response }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useToastStore } from '../stores/toast'
import api from '../api'

const toast = useToastStore()

const channels = ref([])
const logs = ref([])
const loading = ref(false)
const logsLoading = ref(false)
const saving = ref(false)
const testingId = ref(null)
const showCreateModal = ref(false)
const showEditModal = ref(false)
const showLogsModal = ref(false)
const selectedChannel = ref(null)
const testResult = ref(null)

const form = ref({
  name: '',
  url: '',
  method: 'POST',
  headers: {},
  secret: '',
  description: '',
  status: 'active'
})

const headersText = computed({
  get() {
    return JSON.stringify(form.value.headers, null, 2)
  },
  set(val) {
    try {
      form.value.headers = JSON.parse(val || '{}')
    } catch {
      // 忽略解析错误
    }
  }
})

const fetchChannels = async () => {
  loading.value = true
  try {
    const response = await api.get('/webhooks')
    channels.value = response.data
  } catch (error) {
    toast.error('获取 Webhook 列表失败')
  } finally {
    loading.value = false
  }
}

const fetchLogs = async (channelId) => {
  logsLoading.value = true
  try {
    const response = await api.get(`/webhooks/${channelId}/logs`)
    logs.value = response.data
  } catch (error) {
    toast.error('获取日志失败')
  } finally {
    logsLoading.value = false
  }
}

const saveChannel = async () => {
  if (!form.value.name || !form.value.url) {
    toast.error('请填写名称和 URL')
    return
  }

  saving.value = true
  try {
    if (showEditModal.value) {
      await api.put(`/webhooks/${selectedChannel.value.id}`, form.value)
      toast.success('Webhook 更新成功')
    } else {
      await api.post('/webhooks', form.value)
      toast.success('Webhook 创建成功')
    }
    closeModal()
    fetchChannels()
  } catch (error) {
    toast.error(showEditModal.value ? '更新失败' : '创建失败')
  } finally {
    saving.value = false
  }
}

const testChannel = async (channel) => {
  testingId.value = channel.id
  try {
    const response = await api.post(`/webhooks/${channel.id}/test`, {
      message: '这是一条测试消息'
    })
    testResult.value = response.data
    setTimeout(() => { testResult.value = null }, 5000)
  } catch (error) {
    toast.error('测试失败')
  } finally {
    testingId.value = null
  }
}

const editChannel = (channel) => {
  selectedChannel.value = channel
  form.value = {
    name: channel.name,
    url: channel.url,
    method: channel.method,
    headers: channel.headers || {},
    secret: channel.secret || '',
    description: channel.description || '',
    status: channel.status
  }
  showEditModal.value = true
}

const deleteChannel = async (channel) => {
  if (!confirm(`确定要删除 "${channel.name}" 吗？`)) return

  try {
    await api.delete(`/webhooks/${channel.id}`)
    toast.success('删除成功')
    fetchChannels()
  } catch (error) {
    toast.error('删除失败')
  }
}

const viewLogs = (channel) => {
  selectedChannel.value = channel
  showLogsModal.value = true
  fetchLogs(channel.id)
}

const closeModal = () => {
  showCreateModal.value = false
  showEditModal.value = false
  selectedChannel.value = null
  form.value = {
    name: '',
    url: '',
    method: 'POST',
    headers: {},
    secret: '',
    description: '',
    status: 'active'
  }
}

const formatDate = (date) => {
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(fetchChannels)
</script>
