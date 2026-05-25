<template>
  <div class="career-path">
    <h2>职业路径规划</h2>
    
    <div class="select-section">
      <label>选择岗位</label>
      <el-select v-model="selectedPositionId" placeholder="请选择岗位" style="width: 100%" @change="loadCareerPath">
        <el-option
          v-for="position in positions"
          :key="position.id"
          :label="position.nameCn || position.name"
          :value="position.id"
        />
      </el-select>
    </div>
    
    <div class="search-section">
      <el-input
        v-model="searchText"
        placeholder="搜索岗位名称"
        style="width: 300px"
        @keyup.enter="searchPositions"
      >
        <template #append>
          <el-button @click="searchPositions">搜索</el-button>
        </template>
      </el-input>
    </div>
    
    <div class="path-section" v-if="careerPaths.length > 0">
      <h3>职业晋升路径</h3>
      <div v-for="(path, index) in careerPaths" :key="index" class="path-container">
        <div class="path-title">路径 {{ index + 1 }}</div>
        <div class="path-steps">
          <div v-for="(step, stepIndex) in path" :key="step.id" class="path-step">
            <div
              class="step-card"
              :class="{ 'clickable': step.detailUrl }"
              @click="openPositionDetail(step)"
            >
              <div class="step-level" v-if="step.level">
                {{ step.level }}
              </div>
              <h4>{{ step.nameCn || step.name }}</h4>
              <div class="step-info">
                <span class="salary" v-if="step.salaryText">{{ step.salaryText }}</span>
                <span class="company" v-if="step.companyName">{{ step.companyName }}</span>
              </div>
            </div>
            <div v-if="stepIndex < path.length - 1" class="arrow">
              <i class="el-icon-right"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="empty-state" v-else-if="selectedPositionId && !loading">
      <el-empty description="该岗位暂无职业路径数据" />
    </div>
    
    <div class="loading-state" v-else-if="loading">
      <el-skeleton :rows="5" animated />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { positionApi } from '../api/api'

const selectedPositionId = ref('')
const searchText = ref('')
const positions = ref([])
const careerPaths = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(50)
const total = ref(0)

const loadPositions = async () => {
  try {
    const response = await positionApi.getPage(currentPage.value, pageSize.value)
    positions.value = response.data.data
    total.value = response.data.total
  } catch (error) {
    console.error('加载岗位失败:', error)
  }
}

const searchPositions = async () => {
  if (!searchText.value) {
    loadPositions()
    return
  }
  try {
    const response = await positionApi.search(searchText.value)
    positions.value = response.data
  } catch (error) {
    console.error('搜索岗位失败:', error)
  }
}

const loadCareerPath = async () => {
  if (!selectedPositionId.value) {
    careerPaths.value = []
    return
  }

  loading.value = true
  try {
    const response = await positionApi.getCareerPath(selectedPositionId.value)
    careerPaths.value = response.data
  } catch (error) {
    console.error('加载职业路径失败:', error)
    careerPaths.value = []
  } finally {
    loading.value = false
  }
}

const openPositionDetail = (position) => {
  if (position.detailUrl) {
    window.open(position.detailUrl, '_blank')
  }
}

onMounted(() => {
  loadPositions()
})
</script>

<style scoped>
.career-path {
  padding: 20px;
}

.select-section,
.search-section {
  margin-bottom: 20px;
}

.select-section label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.path-section {
  margin-top: 30px;
}

.path-container {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.path-title {
  font-weight: bold;
  margin-bottom: 15px;
  color: #409eff;
}

.path-steps {
  display: flex;
  align-items: center;
  overflow-x: auto;
  padding: 10px 0;
}

.path-step {
  display: flex;
  align-items: center;
}

.step-card {
  background: white;
  padding: 15px;
  border-radius: 8px;
  min-width: 180px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.3s, transform 0.3s;
}

.step-card.clickable {
  cursor: pointer;
}

.step-card.clickable:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  transform: translateY(-2px);
}

.step-level {
  background: #409eff;
  color: white;
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 12px;
  display: inline-block;
  margin-bottom: 8px;
}

.step-card h4 {
  margin: 0 0 10px 0;
  color: #303133;
  font-size: 14px;
}

.step-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.step-info .salary {
  color: #f56c6c;
  font-weight: bold;
  font-size: 13px;
}

.step-info .company {
  color: #606266;
  font-size: 12px;
}

.arrow {
  font-size: 24px;
  color: #909399;
  margin: 0 15px;
}

.empty-state,
.loading-state {
  margin-top: 40px;
}
</style>
