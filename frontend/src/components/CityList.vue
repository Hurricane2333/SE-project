<template>
  <div class="city-list">
    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索城市名称" 
        class="search-input"
        @keyup.enter="handleSearch"
      >
        <template #append>
          <el-button @click="handleSearch">
            <el-icon><Search /></el-icon>
          </el-button>
        </template>
      </el-input>
      
    </div>

    <el-table :data="cities" border class="table">
      <el-table-column prop="name" label="城市名称" width="200" />
    </el-table>

    <el-pagination 
      :total="total" 
      :page-size="pageSize" 
      :current-page="currentPage"
      @current-change="handlePageChange"
      layout="total, prev, pager, next, jumper"
    />

    <!-- 添加/编辑弹窗 -->
    <el-dialog :title="isEdit ? '编辑城市' : '添加城市'" :visible.sync="showAddDialog">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="城市名称">
          <el-input v-model="formData.name" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveCity">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search, Plus } from '@element-plus/icons-vue'
import { cityApi } from '../api/api'

const searchText = ref('')
const cities = ref([])
const total = ref(0)
const pageSize = ref(10)
const currentPage = ref(1)
const showAddDialog = ref(false)
const isEdit = ref(false)
const formData = ref({})

const loadCities = async () => {
  try {
    const response = await cityApi.getPage(currentPage.value, pageSize.value)
    cities.value = response.data.data
    total.value = response.data.total
  } catch (error) {
    console.error('加载城市失败:', error)
  }
}

const handleSearch = async () => {
  if (!searchText.value) {
    loadCities()
    return
  }
  try {
    const response = await cityApi.search(searchText.value)
    cities.value = response.data
    total.value = response.data.length
  } catch (error) {
    console.error('搜索失败:', error)
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadCities()
}

const editCity = (row) => {
  isEdit.value = true
  formData.value = { ...row }
  showAddDialog.value = true
}

const saveCity = async () => {
  try {
    if (isEdit.value) {
      await cityApi.update(formData.value.id, formData.value)
    } else {
      await cityApi.create(formData.value)
    }
    showAddDialog.value = false
    loadCities()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteCity = async (id) => {
  try {
    await cityApi.delete(id)
    loadCities()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

onMounted(() => {
  loadCities()
})
</script>

<style scoped>
.city-list {
  padding: 10px;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-input {
  flex: 1;
  max-width: 300px;
}

.table {
  margin-bottom: 20px;
}
</style>