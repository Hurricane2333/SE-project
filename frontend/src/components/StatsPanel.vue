<template>
  <div class="stats-panel">
    <div class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-icon position-icon">
          📋
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ positionCount }}</div>
          <div class="stat-label">岗位数量</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-icon skill-icon">
          ⚡
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ skillCount }}</div>
          <div class="stat-label">技能数量</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-icon city-icon">
          🌆
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ cityCount }}</div>
          <div class="stat-label">城市数量</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-icon company-icon">
          🏢
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ companyCount }}</div>
          <div class="stat-label">公司数量</div>
        </div>
      </el-card>
    </div>

    <div class="charts-row">
      <el-card title="技能使用频率 TOP10" class="chart-card">
        <el-table :data="skillFrequency" border>
          <el-table-column prop="skillName" label="技能名称" width="150" />
          <el-table-column prop="count" label="使用次数" width="100" />
        </el-table>
      </el-card>
      <el-card title="城市岗位分布" class="chart-card">
        <el-table :data="cityStats" border>
          <el-table-column prop="cityName" label="城市" width="100" />
          <el-table-column prop="positionCount" label="岗位数量" width="100" />
        </el-table>
      </el-card>
    </div>

    <el-card title="公司岗位数量 TOP10" class="chart-card">
      <el-table :data="companyStats" border>
        <el-table-column prop="companyName" label="公司名称" width="200" />
        <el-table-column prop="positionCount" label="岗位数量" width="100" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { positionApi, skillApi, cityApi, companyApi } from '../api/api'

const positionCount = ref(0)
const skillCount = ref(0)
const cityCount = ref(0)
const companyCount = ref(0)
const skillFrequency = ref([])
const cityStats = ref([])
const companyStats = ref([])

const loadStats = async () => {
  try {
    const [posStats, skStats, cityList, compList] = await Promise.all([
      positionApi.getStats(),
      skillApi.getStats(),
      cityApi.getAll(),
      companyApi.getAll()
    ])
    positionCount.value = posStats.data.count
    skillCount.value = skStats.data.count
    cityCount.value = cityList.data.length
    companyCount.value = compList.data.length
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

const loadFrequency = async () => {
  try {
    const response = await skillApi.getFrequency(10)
    skillFrequency.value = response.data
  } catch (error) {
    console.error('加载技能频率失败:', error)
  }
}

const loadCityStats = async () => {
  try {
    const response = await cityApi.getStats()
    cityStats.value = response.data.slice(0, 10)
  } catch (error) {
    console.error('加载城市统计失败:', error)
  }
}

const loadCompanyStats = async () => {
  try {
    const response = await companyApi.getStats(10)
    companyStats.value = response.data
  } catch (error) {
    console.error('加载公司统计失败:', error)
  }
}

onMounted(() => {
  loadStats()
  loadFrequency()
  loadCityStats()
  loadCompanyStats()
})
</script>

<style scoped>
.stats-panel {
  padding: 10px;
}

.stats-cards {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.position-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.skill-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.city-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.company-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: white;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.charts-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  flex: 1;
}
</style>