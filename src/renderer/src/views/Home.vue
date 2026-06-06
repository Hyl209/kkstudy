<template>
  <div class="home">
    <!-- 欢迎横幅 -->
    <section class="welcome-banner animate-fade-in-up">
      <div class="banner-content">
        <div class="banner-text">
          <h2>欢迎回来 👋</h2>
          <p>基于《2025康康笔记中医助理技能》整理，坚持每天练习，考试稳过！</p>
        </div>
        <div class="banner-decoration">
          <span class="deco-icon deco-1">📖</span>
          <span class="deco-icon deco-2">🏥</span>
          <span class="deco-icon deco-3">💊</span>
        </div>
      </div>
    </section>

    <!-- 数据卡片 -->
    <section class="stats-grid">
      <div class="stat-card animate-fade-in-up delay-1" v-for="(stat, idx) in statCards" :key="idx">
        <div class="stat-icon" :style="{ background: stat.gradient }">
          <span>{{ stat.icon }}</span>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stat.value }}</span>
          <span class="stat-label">{{ stat.label }}</span>
        </div>
      </div>
    </section>

    <!-- 功能入口 -->
    <section class="action-grid">
      <div
        class="action-card animate-fade-in-up"
        :class="`delay-${i + 3}`"
        v-for="(action, i) in actions"
        :key="i"
        @click="router.push(action.path)"
      >
        <div class="action-icon" :style="{ background: action.gradient }">
          <el-icon :size="32"><component :is="action.icon" /></el-icon>
        </div>
        <div class="action-body">
          <h3>{{ action.title }}</h3>
          <p>{{ action.desc }}</p>
        </div>
        <div class="action-arrow">→</div>
      </div>
    </section>

    <!-- 学习小贴士 -->
    <section class="tip-card animate-fade-in-up delay-8">
      <div class="tip-icon">💡</div>
      <div class="tip-content">
        <h4>今日学习小贴士</h4>
        <p>{{ dailyTip }}</p>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { Edit, Timer, Trophy, Notebook, DataAnalysis } from '@element-plus/icons-vue';

const router = useRouter();

const todayCount = ref(0);
const todayAccuracy = ref(0);
const totalCount = ref(0);
const wrongCount = ref(0);

const statCards = ref([
  { icon: '📝', value: '0', label: '今日刷题', gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
  { icon: '🎯', value: '0%', label: '今日正确率', gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)' },
  { icon: '📚', value: '0', label: '总题数', gradient: 'linear-gradient(135deg, #F2994A 0%, #F2C94C 100%)' },
  { icon: '❌', value: '0', label: '待复习错题', gradient: 'linear-gradient(135deg, #FF3B30 0%, #FF6B6B 100%)' },
]);

const actions = [
  { icon: Edit, title: '开始刷题', desc: '随机、顺序、按章节练习', path: '/practice', gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
  { icon: Timer, title: '模拟考试', desc: '限时模拟真实考试环境', path: '/exam', gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' },
  { icon: Trophy, title: '答题小游戏', desc: '限时挑战、连胜模式', path: '/game', gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' },
  { icon: Notebook, title: '错题本', desc: '复习薄弱知识点', path: '/wrong', gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)' },
  { icon: DataAnalysis, title: '学习统计', desc: '查看学习进度和趋势', path: '/stats', gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' },
];

const tips = [
  '每天坚持做20道题，考试轻松过！',
  '错题本是最好的复习资料，定期回顾哦～',
  '先做章节练习打基础，再做模拟考试检测水平。',
  '多选题要注意审题，别漏选也别多选。',
  '填空题注意关键词，答案通常在原文中能找到。',
  '小游戏模式可以锻炼答题速度和准确率！',
  '每天统计回顾，了解自己的薄弱环节。',
];

const dailyTip = ref('');

onMounted(async () => {
  // 随机小贴士
  dailyTip.value = tips[Math.floor(Math.random() * tips.length)];

  try {
    const stats = await window.electronAPI.getStats();
    if (stats?.total) {
      totalCount.value = stats.total.total_questions || 0;
    }
    if (stats?.daily?.length > 0) {
      const today = stats.daily[0];
      todayCount.value = today.total_count || 0;
      todayAccuracy.value = today.accuracy || 0;
    }
    const wrong = await window.electronAPI.getWrongQuestions({ is_mastered: false });
    wrongCount.value = wrong.length;

    // 更新卡片数据
    statCards.value[0].value = String(todayCount.value);
    statCards.value[1].value = todayAccuracy.value + '%';
    statCards.value[2].value = String(totalCount.value);
    statCards.value[3].value = String(wrongCount.value);
  } catch (e) {
    console.error('Failed to load stats:', e);
  }
});
</script>

<style scoped>
.home {
  max-width: 1100px;
  margin: 0 auto;
}

/* 欢迎横幅 */
.welcome-banner {
  border-radius: 20px;
  padding: 36px 40px;
  margin-bottom: 28px;
  background: linear-gradient(135deg, #5B6ABF 0%, #8B93E8 50%, #a18cd1 100%);
  color: white;
  position: relative;
  overflow: hidden;
}

.banner-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
  z-index: 1;
}

.banner-text h2 {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 8px;
}

.banner-text p {
  font-size: 15px;
  opacity: 0.9;
  line-height: 1.6;
}

.banner-decoration {
  display: flex;
  gap: 12px;
  position: relative;
}

.deco-icon {
  font-size: 40px;
  display: inline-block;
}

.deco-1 { animation: float 3s ease-in-out infinite; }
.deco-2 { animation: float 3s ease-in-out infinite 0.5s; }
.deco-3 { animation: float 3s ease-in-out infinite 1s; }

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

/* 横幅背景装饰 */
.welcome-banner::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -10%;
  width: 300px;
  height: 300px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 50%;
}

.welcome-banner::after {
  content: '';
  position: absolute;
  bottom: -60%;
  right: 10%;
  width: 200px;
  height: 200px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 50%;
}

/* 数据卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 28px;
}

.stat-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid rgba(91, 106, 191, 0.06);
  box-shadow: 0 1px 3px rgba(91, 106, 191, 0.06);
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 32px rgba(91, 106, 191, 0.12);
}

.stat-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1A1A2E;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #8E8E9F;
  margin-top: 2px;
}

/* 功能入口 */
.action-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
  margin-bottom: 28px;
}

.action-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 18px;
  cursor: pointer;
  border: 1px solid rgba(91, 106, 191, 0.06);
  box-shadow: 0 1px 3px rgba(91, 106, 191, 0.06);
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

.action-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 36px rgba(91, 106, 191, 0.14);
}

.action-card:hover .action-arrow {
  transform: translateX(4px);
  opacity: 1;
}

.action-icon {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.action-body {
  flex: 1;
}

.action-body h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1A1A2E;
  margin-bottom: 4px;
}

.action-body p {
  font-size: 13px;
  color: #8E8E9F;
}

.action-arrow {
  font-size: 20px;
  color: #B8B8CC;
  transition: all 0.25s ease;
  opacity: 0.5;
}

/* 学习小贴士 */
.tip-card {
  background: white;
  border-radius: 16px;
  padding: 20px 28px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid rgba(91, 106, 191, 0.06);
  box-shadow: 0 1px 3px rgba(91, 106, 191, 0.06);
}

.tip-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.tip-content h4 {
  font-size: 14px;
  font-weight: 600;
  color: #1A1A2E;
  margin-bottom: 4px;
}

.tip-content p {
  font-size: 14px;
  color: #4A4A68;
  line-height: 1.6;
}

/* 响应式 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .action-grid {
    grid-template-columns: 1fr;
  }

  .banner-decoration {
    display: none;
  }
}
</style>
