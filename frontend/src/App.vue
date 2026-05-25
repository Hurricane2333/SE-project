<template>
  <div class="app-container">
    <el-container style="height: 100vh;">
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-content">
          <h1>知识图谱管理系统</h1>
          <p>职位-技能-城市-公司关系图谱</p>
        </div>
      </el-header>
      
      <!-- 主体内容 -->
      <el-container>
        <!-- 左侧菜单 -->
        <el-aside width="200px" class="aside">
          <el-menu :default-active="activeMenu" mode="vertical" @select="handleMenuSelect">
            <el-menu-item index="recommend">
              <span>🎯 职位推荐</span>
            </el-menu-item>
            <el-menu-item index="career">
              <span>🚀 职业路径</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        
        <!-- 右侧内容区域 -->
        <el-main class="main">
          <transition name="fade" mode="out-in">
            <component :is="currentComponent" />
          </transition>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import JobRecommendation from './components/JobRecommendation.vue'
import CareerPath from './components/CareerPath.vue'

const activeMenu = ref('recommend')

const componentMap = {
  recommend: JobRecommendation,
  career: CareerPath
}

const currentComponent = computed(() => componentMap[activeMenu.value])

const handleMenuSelect = (index) => {
  activeMenu.value = index
}
</script>

<style scoped>
.app-container {
  height: 100%;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h1 {
  font-size: 20px;
  margin: 0;
}

.header-content p {
  font-size: 12px;
  opacity: 0.8;
  margin: 0;
}

.aside {
  background: #f5f5f5;
  border-right: 1px solid #e8e8e8;
}

.main {
  padding: 20px;
  overflow: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>