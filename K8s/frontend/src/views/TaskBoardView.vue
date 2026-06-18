<template>
  <div class="board-container">
    <el-card class="board-card" shadow="hover">
      <template #header>
        <div class="card-header" style="display: flex; justify-content: space-between; align-items: center;">
          <h2 style="margin: 0; color: #303133;">📝 {{ userStore.username }} 的看板</h2>
          <el-button type="danger" plain @click="handleLogout">登出</el-button>
        </div>
      </template>

      <div class="category-area" style="margin-bottom: 20px; padding-bottom: 15px; border-bottom: 1px solid #ebeef5;">
        <span style="font-weight: 600; color: #606266; margin-right: 15px;">我的分類標籤：</span>
        <el-tag 
          v-for="cat in categories" 
          :key="cat.id" 
          :color="cat.color" 
          style="color: white; border: none; margin-right: 10px;"
        >
          {{ cat.name }}
        </el-tag>
        <el-button type="success" plain size="small" @click="showCategoryDialog = true">
          + 新增分類
        </el-button>
      </div>

      <div class="add-task-area" style="margin-bottom: 20px; display: flex; gap: 10px;">
        <el-input 
          v-model="newTaskTitle" 
          placeholder="新增任務..." 
          @keyup.enter="addTask"
          clearable
          style="flex: 1;"
        ></el-input>
        
        <el-select v-model="selectedCategoryId" placeholder="無分類" clearable style="width: 150px;">
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          >
            <span :style="{ color: cat.color, marginRight: '8px' }">●</span>{{ cat.name }}
          </el-option>
        </el-select>

        <el-button type="primary" @click="addTask">新增任務</el-button>
      </div>

      <div class="filter-toolbar" style="margin-bottom: 15px; display: flex; gap: 15px; background-color: #f8f9fa; padding: 12px 15px; border-radius: 8px;">
        <el-input
          v-model="searchKeyword"
          placeholder="🔍 搜尋任務關鍵字..."
          clearable
          style="width: 250px;"
        ></el-input>

        <el-select v-model="filterCategoryId" placeholder="📁 所有分類" style="width: 160px;">
          <el-option label="📁 所有分類" value=""></el-option>
          <el-option label="📂 無分類任務" :value="null"></el-option>
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          >
            <span :style="{ color: cat.color, marginRight: '8px' }">●</span>{{ cat.name }}
          </el-option>
        </el-select>
      </div>

      <el-table :data="filteredTasks" style="width: 100%" v-loading="loading" empty-text="沒有符合條件的任務喔！">
        <el-table-column width="60">
          <template #default="scope">
            <el-checkbox v-model="scope.row.isDone" @change="toggleTaskStatus(scope.row)"></el-checkbox>
          </template>
        </el-table-column>
        
        <el-table-column prop="title" label="任務內容" min-width="200">
          <template #default="scope">
            <span :style="{ textDecoration: scope.row.isDone ? 'line-through' : 'none', color: scope.row.isDone ? '#909399' : '#303133' }">
              {{ scope.row.title }}
            </span>
          </template>
        </el-table-column>

        <el-table-column label="所屬分類" width="160">
          <template #default="scope">
            <el-select 
              v-model="scope.row.category_id" 
              placeholder="無分類" 
              size="small" 
              clearable 
              @change="updateTaskCategory(scope.row)"
            >
              <el-option label="無分類" :value="null"></el-option>
              <el-option
                v-for="cat in categories"
                :key="cat.id"
                :label="cat.name"
                :value="cat.id"
              >
                <span :style="{ color: cat.color, marginRight: '8px' }">●</span>{{ cat.name }}
              </el-option>
            </el-select>
          </template>
        </el-table-column>

        <el-table-column fixed="right" label="操作" width="100">
          <template #default="scope">
            <el-button type="danger" size="small" @click="deleteTask(scope.row.id)">刪除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showCategoryDialog" title="新增自訂分類" width="350px">
      <el-input v-model="newCategory.name" placeholder="請輸入分類名稱 (如：專題、生活)" />
      <div style="margin-top: 20px; display: flex; align-items: center; gap: 10px;">
        <span>選擇標籤顏色：</span>
        <el-color-picker v-model="newCategory.color" />
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCategoryDialog = false">取消</el-button>
          <el-button type="primary" @click="createCategory" :loading="dialogLoading">確定新增</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
// 【新增引入】：從 vue 中引入 computed
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api/index'

const router = useRouter()
const userStore = useUserStore()

const tasks = ref([])
const categories = ref([])
const newTaskTitle = ref('')
const selectedCategoryId = ref(null)

// 【新增狀態】：搜尋關鍵字與篩選分類
const searchKeyword = ref('')
const filterCategoryId = ref('') // 空字串代表「所有分類」

const loading = ref(false)
const showCategoryDialog = ref(false)
const dialogLoading = ref(false)

const newCategory = reactive({
  name: '',
  color: '#409EFF'
})

// ==========================================
// 【核心魔法】：計算屬性即時篩選
// ==========================================
const filteredTasks = computed(() => {
  return tasks.value.filter(task => {
    // 1. 分類比對邏輯
    let matchCategory = true;
    if (filterCategoryId.value !== '') {
      // 如果有選擇特定分類，就檢查 task 的 category_id 是否一致
      // (包含選擇「無分類任務」時，filterCategoryId.value 會是 null)
      matchCategory = task.category_id === filterCategoryId.value;
    }

    // 2. 關鍵字比對邏輯 (轉成小寫，避免大小寫搜尋不到)
    const matchKeyword = task.title.toLowerCase().includes(searchKeyword.value.toLowerCase());

    // 必須同時符合分類條件與關鍵字條件
    return matchCategory && matchKeyword;
  });
});
// ==========================================

const handleLogout = () => {
  userStore.logout()
  ElMessage.info('已登出')
  router.push('/login')
}

const fetchCategories = async () => {
  try {
    const res = await api.get('/categories')
    categories.value = res.data
  } catch (error) {
    console.error('無法取得分類')
  }
}

const fetchTasks = async () => {
  loading.value = true
  try {
    const response = await api.get('/tasks')
    tasks.value = response.data.map(t => ({
      ...t,
      isDone: t.status === 'done'
    }))
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const createCategory = async () => {
  if (!newCategory.name.trim()) return ElMessage.warning('請輸入分類名稱')
  dialogLoading.value = true
  try {
    await api.post('/categories', {
      name: newCategory.name,
      color: newCategory.color
    })
    ElMessage.success('分類建立成功！')
    showCategoryDialog.value = false
    newCategory.name = '' 
    fetchCategories()     
  } catch (error) {
    ElMessage.error('建立分類失敗')
  } finally {
    dialogLoading.value = false
  }
}

const addTask = async () => {
  if (!newTaskTitle.value.trim()) return
  try {
    await api.post('/tasks', {
      title: newTaskTitle.value,
      description: '',
      category_id: selectedCategoryId.value || null
    })
    ElMessage.success('新增成功！')
    newTaskTitle.value = ''
    selectedCategoryId.value = null 
    fetchTasks()
  } catch (error) {
    ElMessage.error('新增失敗！')
  }
}

const toggleTaskStatus = async (task) => {
  const newStatus = task.isDone ? 'done' : 'pending'
  try {
    await api.put(`/tasks/${task.id}`, { status: newStatus })
    task.status = newStatus 
  } catch (error) {
    task.isDone = !task.isDone
  }
}

const updateTaskCategory = async (task) => {
  try {
    const targetCategoryId = task.category_id === '' ? null : task.category_id;
    await api.put(`/tasks/${task.id}`, { category_id: targetCategoryId })
    ElMessage.success('已更新任務分類')
  } catch (error) {
    ElMessage.error('更新分類失敗！')
    fetchTasks()
  }
}

const deleteTask = async (id) => {
  try {
    await api.delete(`/tasks/${id}`)
    ElMessage.success('已刪除任務')
    fetchTasks()
  } catch (error) {
    ElMessage.error('刪除失敗！')
  }
}

onMounted(async () => {
  await fetchCategories()
  await fetchTasks()
})
</script>

<style scoped>
.board-container {
  display: flex;
  justify-content: center;
  padding: 40px 20px;
}
.board-card {
  width: 100%;
  max-width: 900px; 
  border-radius: 12px;
}
</style>