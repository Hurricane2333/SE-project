<template>
  <div class="company-list">
    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索公司名称" 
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

    <el-table :data="companies" border class="table">
      <el-table-column prop="name" label="公司名称" width="250" />
    </el-table>

    <el-pagination 
      :total="total" 
      :page-size="pageSize" 
      :current-page="currentPage"
      @current-change="handlePageChange"
      layout="total, prev, pager, next, jumper"
    />

    <!-- 添加/编辑弹窗 -->
    <el-dialog :title="isEdit ? '编辑公司' : '添加公司'" :visible.sync="showAddDialog">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="公司名称">
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="行业">
          <el-input v-model="formData.industry" />
        </el-form-item>
        <el-form-item label="公司性质">
          <el-input v-model="formData.companyType" />
        </el-form-item>
        <el-form-item label="公司规模">
          <el-input v-model="formData.companyScale" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveCompany">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search, Plus } from '@element-plus/icons-vue'
import { companyApi } from '../api/api'

const searchText = ref('')
const companies = ref([])
const total = ref(0)
const pageSize = ref(10)
const currentPage = ref(1)
const showAddDialog = ref(false)
const isEdit = ref(false)
const formData = ref({})

const loadCompanies = async () => {
  try {
    const response = await companyApi.getPage(currentPage.value, pageSize.value)
    companies.value = response.data.data
    total.value = response.data.total
  } catch (error) {
    console.error('加载公司失败:', error)
  }
}

const handleSearch = async () => {
  if (!searchText.value) {
    loadCompanies()
    return
  }
  try {
    const response = await companyApi.search(searchText.value)
    companies.value = response.data
    total.value = response.data.length
  } catch (error) {
    console.error('搜索失败:', error)
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadCompanies()
}

const editCompany = (row) => {
  isEdit.value = true
  formData.value = { ...row }
  showAddDialog.value = true
}

const saveCompany = async () => {
  try {
    if (isEdit.value) {
      await companyApi.update(formData.value.id, formData.value)
    } else {
      await companyApi.create(formData.value)
    }
    showAddDialog.value = false
    loadCompanies()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteCompany = async (id) => {
  try {
    await companyApi.delete(id)
    loadCompanies()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

onMounted(() => {
  loadCompanies()
})
</script>

<style scoped>
.company-list {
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