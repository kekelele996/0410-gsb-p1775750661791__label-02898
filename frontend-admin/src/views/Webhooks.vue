<template>
  <div class="p-6 space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-white">Webhook 管理</h1>
        <p class="text-dark-400 mt-1">配置回调地址，接收预警推送通知</p>
      </div>
      <button @click="showModal = true" class="btn btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="12" y1="5" x2="12" y2="19"/>
          <line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        添加 Webhook
      </button>
    </div>

    <div class="card bg-gradient-to-r from-blue-500/10 to-transparent border-blue-500/20">
      <div class="flex items-center gap-4">
        <div class="w-12 h-12 bg-blue-500/20 rounded-xl flex items-center justify-center">
          <svg class="w-6 h-6 text-blue-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        </div>
        <div>
          <p class="text-dark-400 text-sm">推送说明</p>
          <p class="text-white">触发预警时，系统会向您配置的回调地址发送 HTTP POST 请求</p>
        </div>
      </div>
    </div>

    <div class="card">
      <h3 class="text-lg font-medium text-white mb-4">我的 Webhook</h3>
      
      <div v-if="loading" class="text-center py-8 text-dark-400">
        加载中...
      </div>
      
      <div v-else-if="webhooks.length === 0" class="text-center py-12">
        <div class="w-16 h-16 bg-dark-800 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-dark-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        </div>
        <p class="text-dark-400">暂无 Webhook 配置</p>
        <p class="text-dark-500 text-sm mt-1">点击上方按钮添加第一个回调地址</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="table">
          <thead>
            <tr>
              <th>名称</th>
              <th>回调地址</th>
              <th>状态</th>
              <th>重试次数</th>
              <th>超时时间</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="webhook in webhooks" :key="webhook.id">
              <td class="font-medium text-white">{{ webhook.name }}</td>
              <td class="font-mono text-sm text-dark-300 max-w-xs truncate" :title="webhook.url">
                {{ webhook.url }}
              </td>
              <td>
                <span
                  class="px-2 py-1 rounded text-xs font-medium"
                  :class="{
                    'bg-green-500/10 text-green-400': webhook.is_enabled,
                    'bg-dark-600 text-dark-400': !webhook.is_enabled
                  }"
                >
                  {{ webhook.is_enabled ? '启用' : '禁用' }}
                </span>
              </td>
              <td class="text-dark-300">{{ webhook.retry_count }} 次</td>
              <td class="text-dark-300">{{ webhook.timeout }} 秒</td>
              <td class="text-dark-400 text-sm">{{ formatDate(webhook.created_at) }}</td>
              <td>
                <div class="flex items-center gap-2">
                  <button
                    @click="toggleStatus(webhook)"
                    class="p-2 hover:bg-dark-700 rounded-lg transition-colors"
                    :title="webhook.is_enabled ? '禁用' : '启用'"
                  >
                    <svg v-if="webhook.is_enabled" class="w-4 h-4 text-yellow-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <circle cx="12" cy="12" r="10"/>
                      <line x1="10" y1="15" x2="10" y2="9"/>
                      <line x1="14" y1="15" x2="14" y2="9"/>
                    </svg>
                    <svg v-else class="w-4 h-4 text-green-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polygon points="5 3 19 12 5 21 5 3"/>
                    </svg>
                  </button>
                  <button
                    @click="confirmDelete(webhook.id)"
                    class="p-2 hover:bg-dark-700 rounded-lg transition-colors text-red-400"
                    title="删除"
                  >
                    <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polyline points="3 6 5 6 21 6"/>
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="card w-full max-w-md">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-lg font-medium text-white">添加 Webhook</h3>
          <button @click="closeModal" class="p-2 hover:bg-dark-700 rounded-lg transition-colors">
            <svg class="w-5 h-5 text-dark-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form @submit.prevent="createWebhook" class="space-y-4">
          <div>
            <label class="block text-sm text-dark-300 mb-2">配置名称</label>
            <input 
              v-model="form.name" 
              type="text" 
              class="input" 
              placeholder="例如：企业微信推送"
              required
            />
          </div>
          <div>
            <label class="block text-sm text-dark-300 mb-2">回调地址 (URL)</label>
            <input 
              v-model="form.url" 
              type="url" 
              class="input" 
              placeholder="https://example.com/webhook"
              required
            />
          </div>
          <div>
            <label class="block text-sm text-dark-300 mb-2">签名密钥 (可选)</label>
            <input 
              v-model="form.secret" 
              type="text" 
              class="input" 
              placeholder="用于验证请求签名，建议填写"
            />
            <p class="text-xs text-dark-500 mt-1">使用 HMAC-SHA256 对请求内容进行签名，您可在接收端验证请求合法性</p>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm text-dark-300 mb-2">重试次数</label>
              <input 
                v-model.number="form.retry_count" 
                type="number" 
                class="input" 
                min="0"
                max="5"
              />
            </div>
            <div>
              <label class="block text-sm text-dark-300 mb-2">超时时间 (秒)</label>
              <input 
                v-model.number="form.timeout" 
                type="number" 
                class="input" 
                min="1"
                max="30"
              />
            </div>
          </div>
          <div class="flex items-center gap-2">
            <input 
              v-model="form.is_enabled" 
              type="checkbox" 
              id="is_enabled" 
              class="rounded bg-dark-700 border-dark-600"
            />
            <label for="is_enabled" class="text-sm text-dark-300">立启用</label>
          </div>
          <div class="pt-4">
            <button type="submit" class="btn btn-primary w-full">
              创建 Webhook
            </button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showDeleteModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="card w-full max-w-sm text-center">
        <div class="w-16 h-16 bg-red-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-red-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3 6 5 6 21 6"/>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
          </svg>
        </div>
        <h3 class="text-lg font-medium text-white mb-2">确认删除</h3>
        <p class="text-dark-400 text-sm mb-6">确定要删除这个 Webhook 配置吗？此操作不可恢复</p>
        <div class="flex items-center gap-3">
          <button @click="showDeleteModal = false" class="btn btn-ghost flex-1">
            取消
          </button>
          <button @click="deleteWebhook" class="btn btn-danger flex-1">
            确认删除
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { webhookApi } from '../api'

const loading = ref(false)
const showModal = ref(false)
const showDeleteModal = ref(false)
const deleteId = ref(null)
const webhooks = ref([])

const form = ref({
  name: '',
  url: '',
  secret: '',
  retry_count: 3,
  timeout: 10,
  is_enabled: true
})

onMounted(() => {
  loadWebhooks()
})

const loadWebhooks = async () => {
  loading.value = true
  try {
    const response = await webhookApi.getWebhooks()
    webhooks.value = response.data.data || response.data
  } catch (error) {
    console.error('加载 Webhook 失败:', error)
  } finally {
    loading.value = false
  }
}

const createWebhook = async () => {
  try {
    await webhookApi.createWebhook(form.value)
    closeModal()
    loadWebhooks()
  } catch (error) {
    console.error('创建 Webhook 失败:', error)
    alert(error.response?.data?.detail || '创建失败，请重试')
  }
}

const toggleStatus = async (webhook) => {
  try {
    await webhookApi.updateWebhook(webhook.id, {
      ...webhook,
      is_enabled: !webhook.is_enabled
    })
    loadWebhooks()
  } catch (error) {
    console.error('更新状态失败:', error)
  }
}

const confirmDelete = (id) => {
  deleteId.value = id
  showDeleteModal.value = true
}

const deleteWebhook = async () => {
  try {
    await webhookApi.deleteWebhook(deleteId.value)
    showDeleteModal.value = false
    loadWebhooks()
  } catch (error) {
    console.error('删除 Webhook 失败:', error)
  }
}

const closeModal = () => {
  showModal.value = false
  form.value = {
    name: '',
    url: '',
    secret: '',
    retry_count: 3,
    timeout: 10,
    is_enabled: true
  }
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>