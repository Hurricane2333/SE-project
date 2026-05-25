<template>
  <div class="skill-list">
    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索技能名称" 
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

    <el-table :data="skills" border class="table">
      <el-table-column prop="name" label="技能名称" width="200" />
    </el-table>

    <el-pagination 
      :total="total" 
      :page-size="pageSize" 
      :current-page="currentPage"
      @current-change="handlePageChange"
      layout="total, prev, pager, next, jumper"
    />

    <!-- 添加/编辑弹窗 -->
    <el-dialog :title="isEdit ? '编辑技能' : '添加技能'" :visible.sync="showAddDialog">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="技能名称">
          <el-input v-model="formData.name" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveSkill">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search, Plus } from '@element-plus/icons-vue'
import { skillApi } from '../api/api'

const searchText = ref('')
const skills = ref([])
const total = ref(0)
const pageSize = ref(10)
const currentPage = ref(1)
const showAddDialog = ref(false)
const isEdit = ref(false)
const formData = ref({})

const loadSkills = async () => {
  try {
    const response = await skillApi.getPage(currentPage.value, pageSize.value)
    skills.value = response.data.data
    total.value = response.data.total
  } catch (error) {
    console.error('加载技能失败:', error)
  }
}

const handleSearch = async () => {
  if (!searchText.value) {
    loadSkills()
    return
  }
  try {
    const response = await skillApi.search(searchText.value)
    skills.value = response.data
    total.value = response.data.length
  } catch (error) {
    console.error('搜索失败:', error)
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadSkills()
}

const editSkill = (row) => {
  isEdit.value = true
  formData.value = { ...row }
  showAddDialog.value = true
}

const saveSkill = async () => {
  try {
    if (isEdit.value) {
      await skillApi.update(formData.value.id, formData.value)
    } else {
      await skillApi.create(formData.value)
    }
    showAddDialog.value = false
    loadSkills()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteSkill = async (id) => {
  try {
    await skillApi.delete(id)
    loadSkills()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

onMounted(() => {
  loadSkills()
})
</script>

<style scoped>
.skill-list {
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