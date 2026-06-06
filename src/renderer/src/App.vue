<template>
  <el-config-provider :locale="zhCn">
    <el-container class="app-container">
      <el-header class="app-header glass">
        <div class="logo" @click="router.push('/')">
          <span class="logo-icon">📋</span>
          <h1>中医助理刷题</h1>
        </div>
        <el-menu
          mode="horizontal"
          :router="true"
          :default-active="route.path"
          class="nav-menu"
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>
            <span>首页</span>
          </el-menu-item>
          <el-menu-item index="/practice">
            <el-icon><Edit /></el-icon>
            <span>刷题</span>
          </el-menu-item>
          <el-menu-item index="/exam">
            <el-icon><Timer /></el-icon>
            <span>模拟考试</span>
          </el-menu-item>
          <el-menu-item index="/game">
            <el-icon><Trophy /></el-icon>
            <span>小游戏</span>
          </el-menu-item>
          <el-menu-item index="/wrong">
            <el-icon><Notebook /></el-icon>
            <span>错题本</span>
          </el-menu-item>
          <el-menu-item index="/stats">
            <el-icon><DataAnalysis /></el-icon>
            <span>统计</span>
          </el-menu-item>
        </el-menu>
      </el-header>
      <el-main class="app-main">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-config-provider>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import zhCn from 'element-plus/es/locale/lang/zh-cn';
import { HomeFilled, Edit, Timer, Notebook, DataAnalysis, Trophy } from '@element-plus/icons-vue';

const route = useRoute();
const router = useRouter();
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei',
    'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}

.app-container {
  min-height: 100vh;
}

.app-header {
  display: flex;
  align-items: center;
  padding: 0 28px;
  height: 64px;
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid rgba(91, 106, 191, 0.08);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-right: 48px;
  cursor: pointer;
  transition: opacity 0.25s;
  user-select: none;
}

.logo:hover {
  opacity: 0.8;
}

.logo-icon {
  font-size: 26px;
  line-height: 1;
}

.logo h1 {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, #5B6ABF 0%, #8B93E8 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  white-space: nowrap;
}

.nav-menu {
  flex: 1;
  border-bottom: none !important;
  background: transparent;
}

.nav-menu .el-menu-item {
  font-size: 14px;
  font-weight: 500;
  color: #4A4A68;
  border-radius: 8px;
  margin: 0 2px;
  padding: 0 16px;
  height: 40px;
  line-height: 40px;
  transition: all 0.25s ease;
}

.nav-menu .el-menu-item:hover {
  background: rgba(91, 106, 191, 0.06);
  color: #5B6ABF;
}

.nav-menu .el-menu-item.is-active {
  color: #5B6ABF;
  background: rgba(91, 106, 191, 0.1);
  font-weight: 600;
}

.nav-menu .el-menu-item .el-icon {
  margin-right: 4px;
  font-size: 16px;
}

.app-main {
  padding: 24px;
  min-height: calc(100vh - 64px);
  background: #F0F2F8;
}

/* 路由过渡 */
.page-enter-active {
  animation: pageIn 0.38s cubic-bezier(0.16, 1, 0.3, 1);
}

.page-leave-active {
  animation: pageOut 0.18s ease;
}

@keyframes pageIn {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pageOut {
  from {
    opacity: 1;
    transform: translateY(0);
  }
  to {
    opacity: 0;
    transform: translateY(-8px);
  }
}
</style>
