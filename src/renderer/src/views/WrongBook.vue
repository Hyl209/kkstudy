<template>
  <div class="wrong-book">
    <el-card class="wrong-card animate-fade-in-up">
      <template #header>
        <div class="wrong-header">
          <span class="header-title">📕 错题本</span>
          <div class="filters">
            <el-select v-model="filterType" placeholder="题型筛选" clearable size="default">
              <el-option label="全部" value="" />
              <el-option label="单选题" value="single" />
              <el-option label="多选题" value="multiple" />
              <el-option label="判断题" value="boolean" />
              <el-option label="填空题" value="blank" />
              <el-option label="简答题" value="essay" />
            </el-select>
            <el-select v-model="filterMastered" placeholder="掌握状态" clearable size="default">
              <el-option label="全部" value="" />
              <el-option label="未掌握" :value="false" />
              <el-option label="已掌握" :value="true" />
            </el-select>
            <el-button type="primary" @click="startWrongPractice">错题练习 📝</el-button>
          </div>
        </div>
      </template>

      <!-- 错题列表 -->
      <div class="wrong-list">
        <el-empty v-if="filteredQuestions.length === 0" description="暂无错题，继续保持！🎉" />

        <div v-for="(item, idx) in filteredQuestions" :key="item.id" class="wrong-item animate-fade-in-up" :style="{ animationDelay: `${idx * 0.05}s` }">
          <div class="wrong-info">
            <el-tag :type="getTagType(item.question.type)" size="small" effect="dark" round>
              {{ getTypeName(item.question.type) }}
            </el-tag>
            <span class="wrong-count">❌ 错误 {{ item.wrong_count }} 次</span>
            <el-tag v-if="item.is_mastered" type="success" size="small" effect="plain" round>✅ 已掌握</el-tag>
          </div>

          <div class="wrong-content">
            {{ item.question.content }}
          </div>

          <div class="wrong-options" v-if="item.question.options">
            <div v-for="option in item.question.options" :key="option" class="option">
              {{ option }}
            </div>
          </div>

          <div class="wrong-answer">
            <p><strong>正确答案：</strong>{{ formatAnswer(item.question.answer) }}</p>
            <p v-if="item.question.explanation"><strong>解析：</strong>{{ item.question.explanation }}</p>
          </div>

          <div class="wrong-actions">
            <el-button size="small" @click="viewDetail(item)">查看详情</el-button>
            <el-button
              size="small"
              :type="item.is_mastered ? 'info' : 'success'"
              @click="toggleMastered(item)"
            >
              {{ item.is_mastered ? '取消掌握' : '标记掌握 ✓' }}
            </el-button>
          </div>
        </div>
      </div>

      <!-- 统计信息 -->
      <div class="wrong-stats">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="stat-box">
              <span class="stat-num">{{ wrongQuestions.length }}</span>
              <span class="stat-label">总错题数</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-box warning">
              <span class="stat-num">{{ unmasteredCount }}</span>
              <span class="stat-label">未掌握</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-box success">
              <span class="stat-num">{{ masteredCount }}</span>
              <span class="stat-label">已掌握</span>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetail" title="错题详情" width="600" class="detail-dialog">
      <div v-if="selectedQuestion" class="detail-content">
        <div class="detail-header">
          <el-tag :type="getTagType(selectedQuestion.question.type)" effect="dark" round>
            {{ getTypeName(selectedQuestion.question.type) }}
          </el-tag>
          <span class="detail-count">错误次数: {{ selectedQuestion.wrong_count }}</span>
        </div>

        <div class="detail-question">
          {{ selectedQuestion.question.content }}
        </div>

        <div v-if="selectedQuestion.question.options" class="detail-options">
          <div v-for="option in selectedQuestion.question.options" :key="option" class="option">{{ option }}</div>
        </div>

        <div class="detail-answer">
          <p><strong>正确答案：</strong>{{ formatAnswer(selectedQuestion.question.answer) }}</p>
          <p v-if="selectedQuestion.question.explanation">
            <strong>解析：</strong>{{ selectedQuestion.question.explanation }}
          </p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { QuestionType, WrongQuestion } from '../types';

const router = useRouter();
const filterType = ref('');
const filterMastered = ref<boolean | ''>('');
const showDetail = ref(false);
const selectedQuestion = ref<WrongQuestion | null>(null);
const wrongQuestions = ref<WrongQuestion[]>([]);

onMounted(async () => {
  try { wrongQuestions.value = await window.electronAPI.getWrongQuestions(); }
  catch (e) { console.error('Failed to load wrong questions:', e); }
});

const filteredQuestions = computed(() => wrongQuestions.value.filter(item => {
  if (filterType.value && item.question.type !== filterType.value) return false;
  if (filterMastered.value !== '' && item.is_mastered !== filterMastered.value) return false;
  return true;
}));

const unmasteredCount = computed(() => wrongQuestions.value.filter(q => !q.is_mastered).length);
const masteredCount = computed(() => wrongQuestions.value.filter(q => q.is_mastered).length);

function getTagType(type: QuestionType) {
  const types: Record<QuestionType, string> = { single: '', multiple: 'success', boolean: 'warning', blank: 'info', essay: 'danger' };
  return types[type] || '';
}
function getTypeName(type: QuestionType) {
  const names: Record<QuestionType, string> = { single: '单选题', multiple: '多选题', boolean: '判断题', blank: '填空题', essay: '简答题' };
  return names[type] || '';
}
function formatAnswer(answer: string | string[]) { return Array.isArray(answer) ? answer.join(', ') : answer; }
function viewDetail(item: WrongQuestion) { selectedQuestion.value = item; showDetail.value = true; }

async function toggleMastered(item: WrongQuestion) {
  try {
    await window.electronAPI.markAsMastered(item.question_id);
    item.is_mastered = !item.is_mastered;
    item.mastered_at = item.is_mastered ? new Date().toISOString() : null;
  } catch (e) { console.error('Failed to toggle mastered:', e); }
}

function startWrongPractice() { router.push('/practice?mode=wrong'); }
</script>

<style scoped>
.wrong-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
}

.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #1A1A2E;
}

.filters { display: flex; gap: 10px; align-items: center; }

.wrong-list { min-height: 300px; }

.wrong-item {
  padding: 20px;
  margin-bottom: 16px;
  border: 1px solid #E5E7F0;
  border-radius: 16px;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.wrong-item:hover {
  box-shadow: 0 8px 24px rgba(91, 106, 191, 0.1);
  transform: translateY(-2px);
}

.wrong-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.wrong-count { color: #FF3B30; font-size: 13px; font-weight: 500; }

.wrong-content {
  font-size: 15px;
  line-height: 1.7;
  margin-bottom: 12px;
  padding: 14px;
  background: #F5F7FC;
  border-radius: 10px;
  color: #1A1A2E;
}

.wrong-options { margin-bottom: 12px; padding-left: 20px; }
.option { margin: 5px 0; color: #4A4A68; font-size: 14px; }

.wrong-answer {
  padding: 14px;
  background: rgba(91, 106, 191, 0.06);
  border-radius: 10px;
  margin-bottom: 12px;
  font-size: 14px;
  line-height: 1.7;
  color: #4A4A68;
}

.wrong-answer p { margin: 5px 0; }

.wrong-actions { display: flex; gap: 10px; justify-content: flex-end; }

.wrong-stats {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #E5E7F0;
}

.stat-box {
  text-align: center;
  padding: 16px;
  border-radius: 12px;
  background: #F5F7FC;
}

.stat-box.warning { background: rgba(255, 149, 0, 0.06); }
.stat-box.success { background: rgba(52, 199, 89, 0.06); }

.stat-num {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: #1A1A2E;
}

.stat-label { font-size: 13px; color: #8E8E9F; }

/* 详情 */
.detail-content { padding: 10px 0; }
.detail-header { display: flex; align-items: center; gap: 15px; margin-bottom: 16px; }
.detail-count { color: #FF3B30; font-size: 14px; }
.detail-question { font-size: 16px; line-height: 1.8; margin-bottom: 16px; padding: 16px; background: #F5F7FC; border-radius: 12px; color: #1A1A2E; }
.detail-options { margin-bottom: 16px; padding-left: 20px; }
.detail-answer { padding: 16px; background: rgba(91, 106, 191, 0.06); border-radius: 12px; font-size: 14px; line-height: 1.7; color: #4A4A68; }
.detail-answer p { margin: 8px 0; }
</style>
