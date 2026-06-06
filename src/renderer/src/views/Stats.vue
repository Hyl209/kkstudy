<template>
  <div class="stats">
    <el-card class="stats-card animate-fade-in-up">
      <template #header>
        <span class="header-title">📊 学习统计</span>
      </template>

      <!-- 总览 -->
      <div class="stats-overview">
        <el-row :gutter="20">
          <el-col :span="6" v-for="(item, idx) in overviewCards" :key="idx">
            <div class="overview-card animate-fade-in-up" :style="{ animationDelay: `${idx * 0.08}s` }">
              <span class="ov-icon">{{ item.icon }}</span>
              <span class="ov-value">{{ item.value }}</span>
              <span class="ov-label">{{ item.label }}</span>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- 学习趋势 -->
      <div class="stats-section">
        <h3>📈 学习趋势（近7天）</h3>
        <div class="trend-chart">
          <div v-for="day in weeklyTrend" :key="day.date" class="trend-item">
            <div class="trend-bar-wrapper">
              <div class="trend-bar" :style="{ height: maxCount > 0 ? `${(day.count / maxCount) * 100}%` : '0%' }">
                <span class="trend-value">{{ day.count }}</span>
              </div>
            </div>
            <span class="trend-label">{{ day.label }}</span>
          </div>
        </div>
      </div>

      <!-- 章节掌握情况 -->
      <div class="stats-section">
        <h3>📚 章节掌握情况</h3>
        <div class="chapter-stats">
          <div v-for="(chapter, idx) in chapterStats" :key="chapter.id" class="chapter-item animate-fade-in-up" :style="{ animationDelay: `${idx * 0.05}s` }">
            <div class="chapter-info">
              <span class="chapter-name">{{ chapter.name }}</span>
              <span class="chapter-accuracy" :class="getAccuracyClass(chapter.accuracy)">{{ chapter.accuracy }}%</span>
            </div>
            <el-progress
              :percentage="chapter.accuracy"
              :stroke-width="8"
              :color="getProgressColor(chapter.accuracy)"
              :show-text="false"
            />
            <div class="chapter-detail">
              <span>做题: {{ chapter.total }}题</span>
              <span>正确: {{ chapter.correct }}题</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 题型分析 -->
      <div class="stats-section">
        <h3>🧩 题型分析</h3>
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="type-chart">
              <div v-for="type in typeStats" :key="type.type" class="type-item">
                <div class="type-info">
                  <el-tag :type="getTagType(type.type)" effect="dark" round>{{ getTypeName(type.type) }}</el-tag>
                  <span class="type-count">{{ type.count }}题</span>
                </div>
                <el-progress :percentage="type.accuracy" :stroke-width="8" :color="getProgressColor(type.accuracy)" />
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="type-summary">
              <h4>各题型正确率</h4>
              <div v-for="type in typeStats" :key="type.type" class="summary-item">
                <span>{{ getTypeName(type.type) }}</span>
                <span :class="getAccuracyClass(type.accuracy)">{{ type.accuracy }}%</span>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- 每日学习记录 -->
      <div class="stats-section">
        <h3>📅 每日学习记录</h3>
        <el-table :data="dailyRecords" style="width: 100%" :header-cell-style="{ background: '#F5F7FC', color: '#1A1A2E', fontWeight: '600' }">
          <el-table-column prop="date" label="日期" width="120" />
          <el-table-column prop="count" label="做题数" width="100" />
          <el-table-column prop="correct" label="正确数" width="100" />
          <el-table-column prop="accuracy" label="正确率" width="100">
            <template #default="{ row }">
              <span :class="getAccuracyClass(row.accuracy)">{{ row.accuracy }}%</span>
            </template>
          </el-table-column>
          <el-table-column prop="time" label="用时" />
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { QuestionType } from '../types';

const totalStats = ref({ totalQuestions: 0, accuracy: 0, studyDays: 0, totalTime: 0 });
const weeklyTrend = ref<{ date: string; count: number; label: string }[]>([]);
const chapterStats = ref<{ id: number; name: string; total: number; correct: number; accuracy: number }[]>([]);
const typeStats = ref<{ type: QuestionType; count: number; accuracy: number }[]>([]);
const dailyRecords = ref<{ date: string; count: number; correct: number; accuracy: number; time: string }[]>([]);

const overviewCards = computed(() => [
  { icon: '📝', value: totalStats.value.totalQuestions, label: '总做题数' },
  { icon: '🎯', value: totalStats.value.accuracy + '%', label: '正确率' },
  { icon: '📅', value: totalStats.value.studyDays, label: '学习天数' },
  { icon: '⏱️', value: formatTime(totalStats.value.totalTime), label: '总用时' },
]);

onMounted(async () => {
  try {
    const stats = await window.electronAPI.getStats();
    if (stats?.total) {
      totalStats.value = {
        totalQuestions: stats.total.total_questions,
        accuracy: stats.total.accuracy,
        studyDays: stats.total.study_days,
        totalTime: stats.total.total_time
      };
    }
    if (stats?.daily) {
      const dayNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
      weeklyTrend.value = stats.daily.slice(0, 7).map(d => {
        const dateObj = new Date(d.date);
        return { date: d.date, count: d.total_count, label: dayNames[dateObj.getDay()] };
      }).reverse();
      dailyRecords.value = stats.daily.slice(0, 5).map(d => {
        const secs = d.time_spent;
        const h = Math.floor(secs / 3600);
        const m = Math.floor((secs % 3600) / 60);
        return {
          date: d.date, count: d.total_count, correct: d.correct_count,
          accuracy: d.accuracy, time: h > 0 ? `${h}小时${m}分` : `${m}分`
        };
      });
    }
    if (stats?.chapter) {
      chapterStats.value = stats.chapter.map(c => ({
        id: c.chapter_id, name: c.chapter_name,
        total: c.total_count, correct: c.correct_count, accuracy: c.accuracy
      }));
    }
  } catch (e) {
    console.error('Failed to load stats:', e);
  }
});

const maxCount = computed(() => Math.max(...weeklyTrend.value.map(d => d.count), 1));

function formatTime(seconds: number) {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${h}小时${m}分`;
}

function getProgressColor(accuracy: number) {
  if (accuracy >= 80) return '#34C759';
  if (accuracy >= 60) return '#FF9500';
  return '#FF3B30';
}

function getAccuracyClass(accuracy: number) {
  if (accuracy >= 80) return 'high';
  if (accuracy < 60) return 'low';
  return '';
}

function getTagType(type: QuestionType) {
  const types: Record<QuestionType, string> = { single: '', multiple: 'success', boolean: 'warning', blank: 'info', essay: 'danger' };
  return types[type] || '';
}

function getTypeName(type: QuestionType) {
  const names: Record<QuestionType, string> = { single: '单选题', multiple: '多选题', boolean: '判断题', blank: '填空题', essay: '简答题' };
  return names[type] || '';
}
</script>

<style scoped>
.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #1A1A2E;
}

/* 总览卡片 */
.stats-overview { margin-bottom: 32px; }

.overview-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  text-align: center;
  border: 1px solid rgba(91, 106, 191, 0.06);
  box-shadow: 0 1px 3px rgba(91, 106, 191, 0.06);
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.overview-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(91, 106, 191, 0.12);
}

.ov-icon { font-size: 28px; display: block; margin-bottom: 8px; }
.ov-value { display: block; font-size: 28px; font-weight: 700; color: #1A1A2E; line-height: 1.2; }
.ov-label { display: block; font-size: 13px; color: #8E8E9F; margin-top: 4px; }

/* 段落 */
.stats-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #E5E7F0;
}

.stats-section h3 {
  margin-bottom: 20px;
  font-size: 17px;
  font-weight: 600;
  color: #1A1A2E;
}

/* 趋势图 */
.trend-chart {
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  height: 200px;
  padding: 20px 0;
  background: #F5F7FC;
  border-radius: 12px;
}

.trend-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  justify-content: flex-end;
}

.trend-bar-wrapper {
  flex: 1;
  display: flex;
  align-items: flex-end;
  width: 44px;
}

.trend-bar {
  width: 100%;
  background: linear-gradient(180deg, #5B6ABF 0%, #8B93E8 100%);
  border-radius: 6px 6px 0 0;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  min-height: 24px;
  transition: height 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}

.trend-value {
  color: white;
  font-size: 12px;
  font-weight: 600;
  padding-top: 6px;
}

.trend-label {
  margin-top: 10px;
  font-size: 12px;
  color: #8E8E9F;
}

/* 章节 */
.chapter-stats { display: flex; flex-direction: column; gap: 14px; }

.chapter-item {
  padding: 16px;
  background: #F5F7FC;
  border-radius: 12px;
  transition: all 0.25s ease;
}

.chapter-item:hover {
  background: #ECEEF8;
}

.chapter-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.chapter-name { font-weight: 600; font-size: 15px; color: #1A1A2E; }
.chapter-accuracy { font-size: 20px; font-weight: 700; }
.chapter-detail { display: flex; gap: 20px; margin-top: 8px; font-size: 13px; color: #8E8E9F; }

/* 题型 */
.type-chart { display: flex; flex-direction: column; gap: 14px; }
.type-item { padding: 14px; background: #F5F7FC; border-radius: 12px; }
.type-info { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.type-count { color: #8E8E9F; font-size: 14px; }

.type-summary {
  padding: 20px;
  background: #F5F7FC;
  border-radius: 12px;
}

.type-summary h4 { margin-bottom: 16px; font-size: 15px; font-weight: 600; color: #1A1A2E; }

.summary-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #E5E7F0;
  font-size: 14px;
  color: #4A4A68;
}

.summary-item:last-child { border-bottom: none; }

.high { color: #34C759; font-weight: 700; }
.low { color: #FF3B30; font-weight: 700; }
</style>
