<template>
  <div class="exam">
    <el-card class="exam-card animate-fade-in-up">
      <template #header>
        <div class="exam-header">
          <span class="header-title">📝 模拟考试</span>
          <div v-if="examStarted" class="timer" :class="{ urgent: timeRemaining < 300 }">
            <el-icon><Timer /></el-icon>
            <span>{{ formatTime(timeRemaining) }}</span>
          </div>
        </div>
      </template>

      <!-- 考试设置 -->
      <div v-if="!examStarted" class="exam-settings animate-fade-in-up">
        <div class="settings-icon">🎯</div>
        <h3>配置考试参数</h3>
        <el-form label-width="100px" class="settings-form">
          <el-form-item label="题目数量">
            <el-input-number v-model="examConfig.questionCount" :min="10" :max="100" :step="10" size="large" />
          </el-form-item>
          <el-form-item label="考试时长">
            <el-input-number v-model="examConfig.duration" :min="30" :max="180" :step="15" size="large" />
            <span style="margin-left: 10px; color: #8E8E9F;">分钟</span>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="large" class="start-btn" @click="startExam">
              开始考试 🚀
            </el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 考试中 -->
      <div v-if="examStarted && !examFinished" class="exam-content">
        <!-- 题号导航 -->
        <div class="question-nav">
          <div
            v-for="(q, index) in examQuestions"
            :key="q.id"
            class="nav-dot"
            :class="getNavClass(index)"
            @click="goToQuestion(index)"
          >
            {{ index + 1 }}
          </div>
        </div>

        <!-- 当前题目 -->
        <div v-if="currentExamQuestion" class="question-area animate-scale-in" :key="currentExamIndex">
          <div class="question-header">
            <span class="q-number">第 {{ currentExamIndex + 1 }} 题</span>
            <el-tag :type="getTagType(currentExamQuestion.type)" effect="dark" round>
              {{ getTypeName(currentExamQuestion.type) }}
            </el-tag>
          </div>

          <div class="question-content">
            {{ currentExamQuestion.content }}
          </div>

          <!-- 单选题 -->
          <div v-if="currentExamQuestion.type === 'single'" class="options">
            <div
              v-for="option in currentExamQuestion.options"
              :key="option"
              class="option-item"
              :class="{ selected: examAnswers[currentExamIndex] === option.charAt(0) }"
              @click="examAnswers[currentExamIndex] = option.charAt(0)"
            >
              <span class="option-letter">{{ option.charAt(0) }}</span>
              <span class="option-text">{{ option.substring(3) }}</span>
            </div>
          </div>

          <!-- 多选题 -->
          <div v-if="currentExamQuestion.type === 'multiple'" class="options">
            <div
              v-for="option in currentExamQuestion.options"
              :key="option"
              class="option-item multi"
              :class="{ selected: examAnswersMulti[currentExamIndex]?.includes(option.charAt(0)) }"
              @click="toggleExamMulti(currentExamIndex, option.charAt(0))"
            >
              <span class="option-letter">{{ option.charAt(0) }}</span>
              <span class="option-text">{{ option.substring(3) }}</span>
            </div>
          </div>

          <!-- 判断题 -->
          <div v-if="currentExamQuestion.type === 'boolean'" class="options bool-options">
            <div
              class="option-item bool"
              :class="{ selected: examAnswers[currentExamIndex] === '正确' }"
              @click="examAnswers[currentExamIndex] = '正确'"
            >✅ 正确</div>
            <div
              class="option-item bool"
              :class="{ selected: examAnswers[currentExamIndex] === '错误' }"
              @click="examAnswers[currentExamIndex] = '错误'"
            >❌ 错误</div>
          </div>

          <!-- 填空/简答 -->
          <div v-if="currentExamQuestion.type === 'blank'" class="options">
            <el-input v-model="examAnswers[currentExamIndex]" placeholder="请输入答案" size="large" />
          </div>
          <div v-if="currentExamQuestion.type === 'essay'" class="options">
            <el-input v-model="examAnswers[currentExamIndex]" type="textarea" :rows="4" placeholder="请输入答案" />
          </div>

          <!-- 导航按钮 -->
          <div class="nav-buttons">
            <el-button @click="prevQuestion" :disabled="currentExamIndex === 0">← 上一题</el-button>
            <el-button @click="toggleMark" :type="isMarked ? 'danger' : 'default'" :class="{ 'mark-active': isMarked }">
              {{ isMarked ? '📌 取消标记' : '📌 标记' }}
            </el-button>
            <el-button @click="nextQuestion" :disabled="currentExamIndex >= examQuestions.length - 1">下一题 →</el-button>
          </div>
        </div>

        <!-- 交卷 -->
        <div class="submit-section">
          <el-button type="danger" size="large" class="submit-btn" @click="submitExam">
            交卷 ✅
          </el-button>
        </div>
      </div>

      <!-- 考试结果 -->
      <div v-if="examFinished" class="exam-result animate-scale-in">
        <el-result
          :icon="examResult.accuracy >= 60 ? 'success' : 'warning'"
          :title="examResult.accuracy >= 60 ? '🎉 考试通过！' : '💪 继续努力'"
          :sub-title="`正确率: ${examResult.accuracy}%`"
        >
          <template #extra>
            <div class="result-grid">
              <div class="result-item">
                <span class="result-num">{{ examResult.total }}</span>
                <span class="result-label">总题数</span>
              </div>
              <div class="result-item success">
                <span class="result-num">{{ examResult.correct }}</span>
                <span class="result-label">正确</span>
              </div>
              <div class="result-item danger">
                <span class="result-num">{{ examResult.wrong }}</span>
                <span class="result-label">错误</span>
              </div>
              <div class="result-item info">
                <span class="result-num">{{ formatTime(examResult.timeSpent) }}</span>
                <span class="result-label">用时</span>
              </div>
            </div>
            <div class="result-actions">
              <el-button type="primary" size="large" @click="resetExam">重新考试</el-button>
              <el-button size="large" @click="router.push('/')">返回首页</el-button>
            </div>
          </template>
        </el-result>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { Timer } from '@element-plus/icons-vue';
import { Question, QuestionType } from '../types';

const router = useRouter();

const examConfig = ref({ questionCount: 50, duration: 120 });
const examStarted = ref(false);
const examFinished = ref(false);
const examQuestions = ref<Question[]>([]);
const examAnswers = ref<string[]>([]);
const examAnswersMulti = ref<string[][]>([]);
const currentExamIndex = ref(0);
const markedQuestions = ref<Set<number>>(new Set());
const timeRemaining = ref(0);
let timer: number | null = null;

const examResult = ref({ total: 0, correct: 0, wrong: 0, accuracy: 0, timeSpent: 0 });

const currentExamQuestion = computed(() => examQuestions.value[currentExamIndex.value]);
const isMarked = computed(() => markedQuestions.value.has(currentExamIndex.value));

function getTypeName(type: QuestionType) {
  const names: Record<QuestionType, string> = { single: '单选题', multiple: '多选题', boolean: '判断题', blank: '填空题', essay: '简答题' };
  return names[type] || '';
}

function getTagType(type: QuestionType) {
  const types: Record<QuestionType, string> = { single: '', multiple: 'success', boolean: 'warning', blank: 'info', essay: 'danger' };
  return types[type] || '';
}

function formatTime(seconds: number) {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
}

function getNavClass(index: number) {
  if (markedQuestions.value.has(index)) return 'marked';
  if (examAnswers.value[index] || examAnswersMulti.value[index]?.length > 0) return 'answered';
  if (index === currentExamIndex.value) return 'current';
  return '';
}

function toggleExamMulti(idx: number, letter: string) {
  if (!examAnswersMulti.value[idx]) examAnswersMulti.value[idx] = [];
  const i = examAnswersMulti.value[idx].indexOf(letter);
  if (i > -1) examAnswersMulti.value[idx].splice(i, 1);
  else examAnswersMulti.value[idx].push(letter);
}

async function startExam() {
  try {
    examQuestions.value = await window.electronAPI.getRandomQuestions(examConfig.value.questionCount);
  } catch (e) {
    console.error('Failed to load questions:', e);
    examQuestions.value = [];
  }
  examAnswers.value = new Array(examQuestions.value.length).fill('');
  examAnswersMulti.value = Array.from({ length: examQuestions.value.length }, () => []);
  currentExamIndex.value = 0;
  markedQuestions.value = new Set();
  examStarted.value = true;
  examFinished.value = false;
  timeRemaining.value = examConfig.value.duration * 60;
  timer = window.setInterval(() => {
    timeRemaining.value--;
    if (timeRemaining.value <= 0) submitExam();
  }, 1000);
}

function prevQuestion() { if (currentExamIndex.value > 0) currentExamIndex.value--; }
function nextQuestion() { if (currentExamIndex.value < examQuestions.value.length - 1) currentExamIndex.value++; }
function goToQuestion(index: number) { currentExamIndex.value = index; }

function toggleMark() {
  if (markedQuestions.value.has(currentExamIndex.value)) markedQuestions.value.delete(currentExamIndex.value);
  else markedQuestions.value.add(currentExamIndex.value);
}

function submitExam() {
  if (timer) { clearInterval(timer); timer = null; }
  let correct = 0;
  examQuestions.value.forEach((q, index) => {
    const userAnswer = q.type === 'multiple' ? examAnswersMulti.value[index] : examAnswers.value[index];
    const correctAnswer = q.answer;
    if (q.type === 'multiple') {
      const correctArr = Array.isArray(correctAnswer) ? correctAnswer : [correctAnswer];
      const userArr = Array.isArray(userAnswer) ? userAnswer : [userAnswer];
      if (userArr.sort().join(',') === correctArr.sort().join(',')) correct++;
    } else if (q.type === 'blank') {
      const correctStr = Array.isArray(correctAnswer) ? correctAnswer[0] : correctAnswer;
      if (typeof userAnswer === 'string' && userAnswer.trim() === correctStr.trim()) correct++;
    } else {
      if (userAnswer === correctAnswer) correct++;
    }
  });
  examResult.value = {
    total: examQuestions.value.length, correct, wrong: examQuestions.value.length - correct,
    accuracy: Math.round((correct / examQuestions.value.length) * 100),
    timeSpent: examConfig.value.duration * 60 - timeRemaining.value
  };
  examFinished.value = true;
}

function resetExam() {
  examStarted.value = false;
  examFinished.value = false;
  examQuestions.value = [];
  examAnswers.value = [];
  examAnswersMulti.value = [];
}

onUnmounted(() => { if (timer) clearInterval(timer); });
</script>

<style scoped>
.exam-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #1A1A2E;
}

.timer {
  font-size: 22px;
  font-weight: 700;
  color: #5B6ABF;
  display: flex;
  align-items: center;
  gap: 8px;
  font-variant-numeric: tabular-nums;
}

.timer.urgent {
  color: #FF3B30;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 设置页 */
.exam-settings {
  text-align: center;
  padding: 48px 0;
}

.settings-icon {
  font-size: 56px;
  margin-bottom: 16px;
}

.exam-settings h3 {
  font-size: 22px;
  font-weight: 700;
  color: #1A1A2E;
  margin-bottom: 32px;
}

.settings-form {
  max-width: 400px;
  margin: 0 auto;
}

.start-btn {
  padding: 12px 48px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
}

/* 题号导航 */
.question-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
  padding: 16px;
  background: #F5F7FC;
  border-radius: 12px;
}

.nav-dot {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  background: white;
  border: 1px solid #E5E7F0;
  color: #4A4A68;
  transition: all 0.2s ease;
}

.nav-dot:hover {
  border-color: #8B93E8;
}

.nav-dot.current {
  background: #5B6ABF;
  border-color: #5B6ABF;
  color: white;
}

.nav-dot.answered {
  background: #34C759;
  border-color: #34C759;
  color: white;
}

.nav-dot.marked {
  background: #FF3B30;
  border-color: #FF3B30;
  color: white;
}

/* 题目 */
.question-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.q-number {
  font-size: 15px;
  font-weight: 600;
  color: #5B6ABF;
}

.question-content {
  font-size: 16px;
  line-height: 1.8;
  padding: 20px;
  background: #F5F7FC;
  border-radius: 12px;
  margin-bottom: 24px;
  color: #1A1A2E;
}

.options { margin: 20px 0; }

.option-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  margin-bottom: 10px;
  border: 2px solid #E5E7F0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}

.option-item:hover {
  border-color: #8B93E8;
  transform: translateX(4px);
}

.option-item.selected {
  border-color: #5B6ABF;
  background: rgba(91, 106, 191, 0.08);
}

.option-letter {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: #F0F2F8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
  color: #5B6ABF;
  flex-shrink: 0;
}

.option-item.selected .option-letter {
  background: #5B6ABF;
  color: white;
}

.option-text { font-size: 15px; color: #1A1A2E; }

.bool-options { display: flex; gap: 16px; }
.option-item.bool { flex: 1; justify-content: center; font-size: 16px; font-weight: 500; padding: 20px; }

.nav-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
}

.mark-active {
  animation: pulse 1s infinite;
}

.submit-section {
  text-align: center;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #E5E7F0;
}

.submit-btn {
  padding: 12px 48px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
}

/* 结果 */
.result-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin: 24px 0;
  max-width: 500px;
}

.result-item {
  text-align: center;
  padding: 16px;
  border-radius: 12px;
  background: #F5F7FC;
}

.result-item.success { background: rgba(52, 199, 89, 0.08); }
.result-item.danger { background: rgba(255, 59, 48, 0.06); }
.result-item.info { background: rgba(91, 106, 191, 0.06); }

.result-num {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: #1A1A2E;
}

.result-label {
  font-size: 12px;
  color: #8E8E9F;
  margin-top: 4px;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 20px;
}
</style>
