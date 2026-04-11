<template>
  <div class="p-6 space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-white">Webhook管理</h1>
        <p class="text-dark-400 mt-1">配置HTTP回调地址，实时接收预警推送</p>
      </div>
      <button @click="showModal = true" class="btn btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="12" y1="5" x2="12" y2="19"/>
          <line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        添加Webhook
      </button>
    </div>

    <div class="card bg-gradient-to-r from-primary-500/10 to-transparent border-primary-500/20">
      <div class="flex items-center gap-4">
        <div class="w-12 h-12 bg-primary-500/20 rounded-xl flex items-center justify-center">
          <svg class="w-6 h-6 text-primary-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 3a3 3 0 0 0-3 3v3a3 3 0 0 0 3 3 3 3 0 0 0 3-3V6a3 3 0 0 0-3-3z"/>
            <path d="M18 12a3 3 0 0 0 3 3 3 3 0 0 0-3-3"/>
            <path d="M13 19H6a3 3 0 0 1 0-6h7"/>
          </svg>
        </div>
        <div>
          <p class="text-dark-400 text-sm">已配置Webhook</p>
          <p class="text-2xl font-bold text-white">{{ webhooks.length }} 个</p>
        </div>
      </div>
    </div>

    <div class="card">
      <h3 class="text-lg font-medium text-white mb-4">我的Webhook</h3>
      
      <div v-if="loading" class="text-center py-8 text-dark-400">
        加载中...
      </div>
      
      <div v-else-if="webhooks.length === 0" class="text-center py-12">
        <div class="w-16 h-16 bg-dark-800 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-dark-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 3a3 3 0 0 0-3 3v3a3 3 0 0 0 3 3 3 3 0 0 0 3-3V6a3 3 0 0 0-3-3z"/>
            <path d="M13 19H6a3 3 0 0 1 0-6h7"/>
          </svg>
        </div>
        <p class="text-dark-400">暂无Webhook配置</p>
        <p class="text-dark-500 text-sm mt-1">点击上方按钮添加第一个Webhook</p>
      </div>

      <div v-else class="space-y-4">
        <div v-for="webhook in webhooks" :key="webhook.id" class="p-4 bg-dark-800/50 rounded-xl border border-dark-700">
          <div class="flex items-start justify-between gap-4">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-3 mb-2">
                <h4 class="font-medium text-white truncate">{{ webhook.name }}</h4>
                <span
                  class="px-2 py-1 rounded text-xs font-medium"
                  :class="webhook.status === 'active' ? 'bg-green-500/10 text-green-400' : 'bg-dark-600 text-dark-400'"
                >
                  {{ webhook.status === 'active' ? '启用' : '禁用' }}
                </span>
              </div>
              <p class="text-dark-400 text-sm font-mono truncate mb-2">{{ webhook.url }}</p>
              <div class="flex flex-wrap gap-2">
                <span v-for="event in webhook.events" :key="event" class="px-2 py-0.5 bg-primary-500/10 text-primary-400 rounded text-xs">
                  {{ eventLabels[event] || event }}
                </span>
              </div>
              <p class="text-dark-500 text-xs mt-2">创建时间: {{ formatDate(webhook.created_at) }}</p>
            </div>
            <div class="flex items-center gap-2">
              <button
                @click="toggleStatus(webhook)"
                class="p-2 hover:bg-dark-700 rounded-lg transition-colors"
                :title="webhook.status === 'active' ? '禁用' : '启用'"
              >
                <svg v-if="webhook.status === 'active'" class="w-4 h-4 text-yellow-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/>
                  <line x1="10" y1="15" x2="10" y2="9"/>
                  <line x1="14" y1="15" x2="14" y2="9"/>
                </svg>
                <svg v-else class="w-4 h-4 text-green-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polygon points="5 3 19 12 5 21 5 3"/>
                </svg>
              </button>
              <button
                @click="editWebhook(webhook)"
                class="p-2 hover:bg-dark-700 rounded-lg transition-colors text-primary-400"
                title="编辑"
              >
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                  <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                </svg>
              </button>
              <button
                @click="viewLogs(webhook.id)"
                class="p-2 hover:bg-dark-700 rounded-lg transition-colors text-dark-300"
                title="查看推送日志"
              >
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                </svg>
              </button>
              <button
                @click="confirmDelete(webhook.id)"
                class="p-2 hover:bg-dark-700 rounded-lg transition-colors text-red-400"
                title="删除"
              >
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="3 6 5 6 21 6"/>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showLogModal && currentLogs.length > 0" class="card">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-medium text-white">推送日志 (最近50条)</h3>
        <button @click="showLogModal = false" class="p-2 hover:bg-dark-700 rounded-lg transition-colors">
          <svg class="w-5 h-5 text-dark-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>
      </div>
      <div class="overflow-x-auto">
        <table class="table">
          <thead>
            <tr>
              <th>时间</th>
              <th>事件</th>
              <th>HTTP状态</th>
              <th>错误信息</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in currentLogs" :key="log.id">
              <td class="text-dark-400 text-sm">{{ formatDate(log.created_at) }}</td>
              <td class="text-primary-400">{{ log.event }}</td>
              <td>
                <span
                  v-if="log.response_status"
                  class="px-2 py-1 rounded text-xs font-medium"
                  :class="log.response_status >= 200 && log.response_status < 300 ? 'bg-green-500/10 text-green-400' : 'bg-red-500/10 text-red-400'"
                >
                  {{ log.response_status }}
                </span>
                <span v-else class="px-2 py-1 rounded text-xs font-medium bg-red-500/10 text-red-400">请求失败</span>
              </td>
              <td class="text-red-400 text-sm max-w-xs truncate" :title="log.error_message">
                {{ log.error_message || '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="card w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-lg font-medium text-white">{{ editingId ? '编辑Webhook' : '添加Webhook' }}</h3>
          <button @click="closeModal" class="p-2 hover:bg-dark-700 rounded-lg transition-colors">
            <svg class="w-5 h-5 text-dark-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form @submit.prevent="submitForm" class="space-y-4">
          <div>
            <label class="block text-sm text-dark-300 mb-2">Webhook名称 *</label>
            <input 
              v-model="form.name" 
              @blur="validateName"
              type="text" 
              class="input" 
              :class="{ 'border-red-500 focus:border-red-500': errors.name }"
              placeholder="例如：企业微信告警通知" 
            />
            <p v-if="errors.name" class="text-red-400 text-xs mt-1">{{ errors.name }}</p>
          </div>

          <div>
            <label class="block text-sm text-dark-300 mb-2">回调URL *</label>
            <input 
              v-model="form.url" 
              @blur="validateUrl"
              type="url" 
              class="input" 
              :class="{ 'border-red-500 focus:border-red-500': errors.url }"
              placeholder="https://your-domain.com/webhook" 
            />
            <p v-if="errors.url" class="text-red-400 text-xs mt-1">{{ errors.url }}</p>
            <p v-else class="text-dark-500 text-xs mt-1">请输入有效的HTTP/HTTPS地址</p>
          </div>

          <div>
            <label class="block text-sm text-dark-300 mb-2">签名密钥 (可选)</label>
            <input 
              v-model="form.secret" 
              type="text" 
              class="input" 
              placeholder="用于HMAC-SHA256签名验证" 
            />
            <p class="text-dark-500 text-xs mt-1">
              设置密钥后，请求将携带 X-Webhook-Signature 头部，值为 sha256=HMAC签名
            </p>
          </div>

          <div>
            <label class="block text-sm text-dark-300 mb-2">触发事件 *</label>
            <div class="space-y-2 max-h-32 overflow-y-auto pr-2">
              <label v-for="event in availableEvents" :key="event.value" class="flex items-start gap-3 p-3 bg-dark-800/50 rounded-lg cursor-pointer hover:bg-dark-800 transition-colors">
                <input 
                  type="checkbox" 
                  :value="event.value" 
                  :checked="form.events.includes(event.value)"
                  @change="toggleEvent(event.value)"
                  class="mt-0.5 w-4 h-4 rounded border-dark-600 bg-dark-800 text-primary-500 focus:ring-primary-500"
                />
                <div>
                  <p class="text-white text-sm">{{ event.label }}</p>
                  <p class="text-dark-400 text-xs">{{ event.description }}</p>
                </div>
              </label>
            </div>
            <p v-if="errors.events" class="text-red-400 text-xs mt-1">{{ errors.events }}</p>
          </div>

          <div class="flex gap-3 pt-4">
            <button type="button" @click="closeModal" class="btn btn-secondary flex-1">取消</button>
            <button type="submit" class="btn btn-primary flex-1" :disabled="submitting || !isFormValid">
              {{ submitting ? '保存中...' : '保存' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <Transition name="modal">
      <div v-if="showDeleteConfirm" class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
        <div class="card w-full max-w-sm text-center">
          <div class="w-16 h-16 bg-red-500/10 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-red-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="15" y1="9" x2="9" y2="15"/>
              <line x1="9" y1="9" x2="15" y2="15"/>
            </svg>
          </div>
          <h3 class="text-xl font-semibold text-white mb-2">确认删除</h3>
          <p class="text-dark-400 mb-6">删除后将无法恢复，确定要删除这个Webhook吗？</p>
          <div class="flex gap-3">
            <button @click="showDeleteConfirm = false" class="btn btn-secondary flex-1">取消</button>
            <button @click="deleteWebhook" class="btn btn-danger flex-1">确认删除</button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import dayjs from 'dayjs'
import api from '../api'
import { useToastStore } from '../stores/toast'

const toast = useToastStore()
const webhooks = ref([])
const loading = ref(true)
const showModal = ref(false)
const showLogModal = ref(false)
const submitting = ref(false)
const editingId = ref(null)
const showDeleteConfirm = ref(false)
const deleteTargetId = ref(null)
const currentLogs = ref([])
const availableEvents = ref([])

const eventLabels = {
  'alert.triggered': '预警触发'
}

const form = reactive({
  name: '',
  url: '',
  secret: '',
  events: []
})

const errors = reactive({
  name: '',
  url: '',
  events: ''
})

const isFormValid = computed(() => {
  return form.name.trim().length > 0 && 
         form.url.trim().length > 0 &&
         form.events.length > 0 &&
         !errors.name &&
         !errors.url &&
         !errors.events
})

function validateName() {
  if (!form.name.trim()) {
    errors.name = '请输入Webhook名称'
  } else if (form.name.trim().length < 2) {
    errors.name = '名称至少2个字符'
  } else if (form.name.trim().length > 100) {
    errors.name = '名称不能超过100个字符'
  } else {
    errors.name = ''
  }
}

function validateUrl() {
  if (!form.url.trim()) {
    errors.url = '请输入回调URL'
  } else if (!/^https?:\/\/.+/.test(form.url)) {
    errors.url = 'URL必须以http://或https://开头'
  } else if (form.url.trim().length > 500) {
    errors.url = 'URL不能超过500个字符'
  } else {
    errors.url = ''
  }
}

function validateEvents() {
  if (form.events.length === 0) {
    errors.events = '请至少选择一个触发事件'
  } else {
    errors.events = ''
  }
}

function toggleEvent(eventValue) {
  const index = form.events.indexOf(eventValue)
  if (index === -1) {
    form.events.push(eventValue)
  } else {
    form.events.splice(index, 1)
  }
  validateEvents()
}

function formatDate(date) {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

function resetForm() {
  form.name = ''
  form.url = ''
  form.secret = ''
  form.events = []
  errors.name = ''
  errors.url = ''
  errors.events = ''
  editingId.value = null
}

async function fetchEventsConfig() {
  try {
    const response = await api.get('/api/webhooks/events')
    availableEvents.value = response.data.data || response.data
  } catch (error) {
    availableEvents.value = [{
      value: 'alert.triggered',
      label: '预警触发',
      description: '当价格预警条件满足时触发'
    }]
  }
}

async function fetchWebhooks() {
  try {
    const response = await api.get('/api/webhooks')
    webhooks.value = response.data
  } catch (error) {
    toast.error('获取Webhook列表失败', error.response?.data?.detail || '请稍后重试')
  } finally {
    loading.value = false
  }
}

async function submitForm() {
  validateName()
  validateUrl()
  validateEvents()
  
  if (!isFormValid.value) {
    toast.warning('表单校验失败', '请检查输入内容')
    return
  }
  
  submitting.value = true
  try {
    const payload = {
      name: form.name.trim(),
      url: form.url.trim(),
      secret: form.secret?.trim() || undefined,
      events: form.events
    }
    
    if (editingId.value) {
      await api.put(`/api/webhooks/${editingId.value}`, payload)
      toast.success('更新成功', 'Webhook已成功更新')
    } else {
      await api.post('/api/webhooks', payload)
      toast.success('创建成功', 'Webhook已成功创建')
    }
    showModal.value = false
    resetForm()
    await fetchWebhooks()
  } catch (error) {
    toast.error('保存失败', error.response?.data?.detail || '请检查输入后重试')
  } finally {
    submitting.value = false
  }
}

function editWebhook(webhook) {
  editingId.value = webhook.id
  form.name = webhook.name
  form.url = webhook.url
  form.secret = webhook.secret || ''
  form.events = [...webhook.events]
  showModal.value = true
  errors.name = ''
  errors.url = ''
  errors.events = ''
}

async function toggleStatus(webhook) {
  const newStatus = webhook.status === 'active' ? 'inactive' : 'active'
  try {
    await api.put(`/api/webhooks/${webhook.id}`, { status: newStatus })
    toast.success('状态已更新', newStatus === 'active' ? 'Webhook已启用' : 'Webhook已禁用')
    await fetchWebhooks()
  } catch (error) {
    toast.error('更新失败', error.response?.data?.detail || '请稍后重试')
  }
}

async function viewLogs(webhookId) {
  try {
    const response = await api.get(`/api/webhooks/${webhookId}/logs`)
    currentLogs.value = response.data
    showLogModal.value = true
  } catch (error) {
    toast.error('获取日志失败', error.response?.data?.detail || '请稍后重试')
  }
}

function confirmDelete(id) {
  deleteTargetId.value = id
  showDeleteConfirm.value = true
}

async function deleteWebhook() {
  if (!deleteTargetId.value) return
  try {
    await api.delete(`/api/webhooks/${deleteTargetId.value}`)
    toast.success('删除成功', 'Webhook已删除')
    showDeleteConfirm.value = false
    deleteTargetId.value = null
    await fetchWebhooks()
  } catch (error) {
    toast.error('删除失败', error.response?.data?.detail || '请稍后重试')
  }
}

function closeModal() {
  showModal.value = false
  resetForm()
}

onMounted(() => {
  fetchEventsConfig()
  fetchWebhooks()
})
</script>