<template>
  <div class="practice">
    <el-row :gutter="20">
      <!-- 左侧章节导航 -->
      <el-col :span="6">
        <el-card class="chapter-card animate-fade-in-left">
          <template #header>
            <div class="card-header">
              <span>📂 章节选择</span>
            </div>
          </template>
          <el-tree
            :data="chapters"
            :props="{ label: 'name', children: 'children' }"
            @node-click="handleChapterClick"
            highlight-current
            class="chapter-tree"
          />
        </el-card>
      </el-col>

      <!-- 右侧题目区域 -->
      <el-col :span="18">
        <el-card class="question-card animate-fade-in-right">
          <template #header>
            <div class="practice-header">
              <span class="mode-badge">{{ modeText }}</span>
              <div class="progress-info" v-if="started">
                <span class="progress-text">{{ currentIndex + 1 }} / {{ questions.length }}</span>
                <el-progress
                  :percentage="Math.round(((currentIndex + 1) / questions.length) * 100)"
                  :stroke-width="6"
                  :show-text="false"
                  class="mini-progress"
                />
              </div>
            </div>
          </template>

          <!-- 模式选择 -->
          <div v-if="!started" class="mode-select animate-fade-in-up">
            <h3 class="mode-title">选择练习模式</h3>
            <div class="mode-cards">
              <div
                v-for="mode in modes"
                :key="mode.value"
                class="mode-option"
                :class="{ active: practiceMode === mode.value }"
                @click="practiceMode = mode.value"
              >
                <span class="mode-icon">{{ mode.icon }}</span>
                <span class="mode-name">{{ mode.label }}</span>
                <span class="mode-desc">{{ mode.desc }}</span>
              </div>
            </div>
            <div class="count-setting">
              <span class="count-label">题目数量</span>
              <el-input-number
                v-model="questionCount"
                :min="5"
                :max="100"
                :step="5"
                size="large"
              />
              <span class="count-unit">题</span>
            </div>
            <el-button type="primary" size="large" class="start-btn" @click="startPractice">
              开始练习 🚀
            </el-button>
          </div>

          <!-- 题目展示 -->
          <div v-if="started && currentQuestion" class="question-area animate-scale-in" :key="currentIndex">
            <div class="question-header">
              <el-tag :type="getTagType(currentQuestion.type)" effect="dark" round>
                {{ getTypeName(currentQuestion.type) }}
              </el-tag>
              <span class="difficulty">{{ '★'.repeat(currentQuestion.difficulty) }}{{ '☆'.repeat(5 - currentQuestion.difficulty) }}</span>
            </div>

            <div class="question-content">
              {{ currentQuestion.content }}
            </div>

            <!-- 单选题 -->
            <div v-if="currentQuestion.type === 'single'" class="options">
              <div
                v-for="(option, idx) in currentQuestion.options"
                :key="option"
                class="option-item"
                :class="{
                  selected: userAnswer === option.charAt(0),
                  correct: answered && option.charAt(0) === currentQuestion.answer,
                  wrong: answered && userAnswer === option.charAt(0) && option.charAt(0) !== currentQuestion.answer
                }"
                @click="!answered && (userAnswer = option.charAt(0))"
              >
                <span class="option-letter">{{ option.charAt(0) }}</span>
                <span class="option-text">{{ option.substring(3) }}</span>
              </div>
            </div>

            <!-- 多选题 -->
            <div v-if="currentQuestion.type === 'multiple'" class="options">
              <div
                v-for="option in currentQuestion.options"
                :key="option"
                class="option-item multi"
                :class="{
                  selected: userAnswerMulti.includes(option.charAt(0)),
                  correct: answered && currentQuestion.answer.includes(option.charAt(0)),
                  wrong: answered && userAnswerMulti.includes(option.charAt(0)) && !currentQuestion.answer.includes(option.charAt(0))
                }"
                @click="!answered && toggleMulti(option.charAt(0))"
              >
                <span class="option-letter">{{ option.charAt(0) }}</span>
                <span class="option-text">{{ option.substring(3) }}</span>
              </div>
            </div>

            <!-- 判断题 -->
            <div v-if="currentQuestion.type === 'boolean'" class="options bool-options">
              <div
                class="option-item bool"
                :class="{ selected: userAnswer === '正确', correct: answered && currentQuestion.answer === '正确', wrong: answered && userAnswer === '正确' && currentQuestion.answer !== '正确' }"
                @click="!answered && (userAnswer = '正确')"
              >✅ 正确</div>
              <div
                class="option-item bool"
                :class="{ selected: userAnswer === '错误', correct: answered && currentQuestion.answer === '错误', wrong: answered && userAnswer === '错误' && currentQuestion.answer !== '错误' }"
                @click="!answered && (userAnswer = '错误')"
              >❌ 错误</div>
            </div>

            <!-- 填空题 -->
            <div v-if="currentQuestion.type === 'blank'" class="options">
              <el-input v-model="userAnswer" placeholder="请输入答案" :disabled="answered" size="large" />
            </div>

            <!-- 简答题 -->
            <div v-if="currentQuestion.type === 'essay'" class="options">
              <el-input v-model="userAnswer" type="textarea" :rows="4" placeholder="请输入答案" :disabled="answered" />
            </div>

            <!-- 操作按钮 -->
            <div class="actions">
              <el-button v-if="!answered" type="primary" size="large" @click="submitAnswer" :disabled="!canSubmit" class="submit-btn">
                提交答案
              </el-button>
              <el-button v-if="answered" type="success" size="large" @click="nextQuestion" class="next-btn">
                下一题 →
              </el-button>
            </div>

            <!-- 答案解析 -->
            <transition name="slide-up">
              <div v-if="answered" class="explanation" :class="isCorrect ? 'correct-exp' : 'wrong-exp'">
                <div class="exp-header">
                  <span class="exp-icon">{{ isCorrect ? '✅' : '❌' }}</span>
                  <span class="exp-title">{{ isCorrect ? '回答正确！' : '回答错误' }}</span>
                </div>
                <div class="answer-info">
                  <p><strong>正确答案：</strong>{{ correctAnswer }}</p>
                  <p><strong>你的答案：</strong>{{ userAnswerDisplay }}</p>
                </div>
                <div v-if="currentQuestion.explanation" class="explanation-content">
                  <p><strong>💡 解析：</strong>{{ currentQuestion.explanation }}</p>
                </div>
              </div>
            </transition>
          </div>

          <!-- 完成提示 -->
          <div v-if="started && currentIndex >= questions.length" class="complete animate-scale-in">
            <el-result
              icon="success"
              title="练习完成！🎉"
              :sub-title="`共完成 ${questions.length} 题，正确率 ${accuracy}%`"
            >
              <template #extra>
                <el-button type="primary" size="large" @click="resetPractice">重新开始</el-button>
                <el-button size="large" @click="router.push('/')">返回首页</el-button>
              </template>
            </el-result>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { Question, QuestionType } from '../types';

const router = useRouter();
const route = useRoute();

const chapters = ref<any[]>([]);

const modes = [
  { value: 'random', label: '随机抽题', icon: '🎲', desc: '随机抽取题目练习' },
  { value: 'sequential', label: '顺序刷题', icon: '📋', desc: '按顺序逐题练习' },
  { value: 'chapter', label: '章节刷题', icon: '📂', desc: '选择特定章节练习' },
];

onMounted(async () => {
  try {
    chapters.value = await window.electronAPI.getChapters();
  } catch (e) {
    console.error('Failed to load chapters:', e);
  }
  if (route.query.mode === 'wrong') {
    practiceMode.value = 'random';
    await startWrongPractice();
  }
});

async function startWrongPractice() {
  try {
    const wrong = await window.electronAPI.getWrongQuestions({ is_mastered: false });
    questions.value = wrong.map(w => w.question);
    if (questions.value.length === 0) {
      alert('暂无错题');
      return;
    }
    started.value = true;
    currentIndex.value = 0;
    correctCount.value = 0;
    resetAnswer();
  } catch (e) {
    console.error('Failed to load wrong questions:', e);
  }
}

const practiceMode = ref('random');
const questionCount = ref(20);
const started = ref(false);
const questions = ref<Question[]>([]);
const currentIndex = ref(0);
const userAnswer = ref('');
const userAnswerMulti = ref<string[]>([]);
const answered = ref(false);
const isCorrect = ref(false);
const selectedChapter = ref<number | null>(null);
const correctCount = ref(0);

const currentQuestion = computed(() => questions.value[currentIndex.value]);

const canSubmit = computed(() => {
  if (!currentQuestion.value) return false;
  if (currentQuestion.value.type === 'multiple') return userAnswerMulti.value.length > 0;
  return userAnswer.value !== '';
});

const modeText = computed(() => {
  const modes: Record<string, string> = {
    random: '🎲 随机练习',
    sequential: '📋 顺序练习',
    chapter: '📂 章节练习'
  };
  return modes[practiceMode.value] || '练习';
});

const accuracy = computed(() => {
  if (currentIndex.value === 0) return 0;
  return Math.round((correctCount.value / currentIndex.value) * 100);
});

const correctAnswer = computed(() => {
  if (!currentQuestion.value) return '';
  const answer = currentQuestion.value.answer;
  return Array.isArray(answer) ? answer.join(', ') : answer;
});

const userAnswerDisplay = computed(() => {
  if (currentQuestion.value?.type === 'multiple') {
    return userAnswerMulti.value.join(', ');
  }
  return userAnswer.value;
});

function toggleMulti(letter: string) {
  const idx = userAnswerMulti.value.indexOf(letter);
  if (idx > -1) userAnswerMulti.value.splice(idx, 1);
  else userAnswerMulti.value.push(letter);
}

function getTagType(type: QuestionType) {
  const types: Record<QuestionType, string> = {
    single: '', multiple: 'success', boolean: 'warning', blank: 'info', essay: 'danger'
  };
  return types[type] || '';
}

function getTypeName(type: QuestionType) {
  const names: Record<QuestionType, string> = {
    single: '单选题', multiple: '多选题', boolean: '判断题', blank: '填空题', essay: '简答题'
  };
  return names[type] || '';
}

function handleChapterClick(data: any) {
  selectedChapter.value = data.id;
}

async function startPractice() {
  try {
    if (practiceMode.value === 'random') {
      questions.value = await window.electronAPI.getRandomQuestions(questionCount.value);
    } else if (practiceMode.value === 'chapter' && selectedChapter.value) {
      questions.value = await window.electronAPI.getRandomQuestions(questionCount.value, selectedChapter.value);
    } else {
      const filters = selectedChapter.value ? { chapter_id: selectedChapter.value } : undefined;
      const all = await window.electronAPI.getQuestions(filters);
      questions.value = all.slice(0, questionCount.value);
    }
  } catch (e) {
    console.error('Failed to load questions:', e);
    questions.value = [];
  }
  started.value = true;
  currentIndex.value = 0;
  correctCount.value = 0;
  resetAnswer();
}

function resetAnswer() {
  userAnswer.value = '';
  userAnswerMulti.value = [];
  answered.value = false;
  isCorrect.value = false;
}

function submitAnswer() {
  if (!currentQuestion.value) return;
  answered.value = true;
  const correct = currentQuestion.value.answer;

  if (currentQuestion.value.type === 'multiple') {
    const correctArr = Array.isArray(correct) ? correct : [correct];
    isCorrect.value = userAnswerMulti.value.sort().join(',') === correctArr.sort().join(',');
  } else if (currentQuestion.value.type === 'blank') {
    const correctStr = Array.isArray(correct) ? correct[0] : correct;
    isCorrect.value = userAnswer.value.trim() === correctStr.trim();
  } else {
    isCorrect.value = userAnswer.value === correct;
  }

  if (isCorrect.value) correctCount.value++;
  saveRecord();
}

async function saveRecord() {
  if (!currentQuestion.value) return;
  try {
    await window.electronAPI.addRecord({
      question_id: currentQuestion.value.id,
      user_answer: currentQuestion.value.type === 'multiple' ? userAnswerMulti.value : userAnswer.value,
      is_correct: isCorrect.value,
      mode: route.query.mode === 'wrong' ? 'wrong' : practiceMode.value === 'random' ? 'random' : 'practice',
      time_spent: 0
    });
  } catch (e) {
    console.error('Failed to save record:', e);
  }
}

function nextQuestion() {
  currentIndex.value++;
  resetAnswer();
}

function resetPractice() {
  started.value = false;
  questions.value = [];
  currentIndex.value = 0;
  correctCount.value = 0;
}
</script>

<style scoped>
.practice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mode-badge {
  font-size: 15px;
  font-weight: 600;
  color: #1A1A2E;
}

.progress-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-text {
  font-size: 14px;
  font-weight: 600;
  color: #5B6ABF;
  white-space: nowrap;
}

.mini-progress {
  width: 120px;
}

/* 模式选择 */
.mode-select {
  padding: 20px 0;
}

.mode-title {
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: #1A1A2E;
  margin-bottom: 28px;
}

.mode-cards {
  display: flex;
  gap: 16px;
  margin-bottom: 28px;
}

.mode-option {
  flex: 1;
  padding: 24px 16px;
  border: 2px solid #E5E7F0;
  border-radius: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.mode-option:hover {
  border-color: #8B93E8;
  transform: translateY(-2px);
}

.mode-option.active {
  border-color: #5B6ABF;
  background: rgba(91, 106, 191, 0.06);
  box-shadow: 0 4px 16px rgba(91, 106, 191, 0.15);
}

.mode-icon {
  font-size: 32px;
  display: block;
  margin-bottom: 8px;
}

.mode-name {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: #1A1A2E;
  margin-bottom: 4px;
}

.mode-desc {
  display: block;
  font-size: 12px;
  color: #8E8E9F;
}

.count-setting {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 24px;
}

.count-label {
  font-size: 15px;
  font-weight: 500;
  color: #4A4A68;
}

.count-unit {
  font-size: 14px;
  color: #8E8E9F;
}

.start-btn {
  display: block;
  margin: 0 auto;
  padding: 12px 48px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
}

/* 题目区域 */
.question-area {
  padding: 8px 0;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.difficulty {
  color: #FF9500;
  font-size: 14px;
  letter-spacing: 2px;
}

.question-content {
  font-size: 16px;
  line-height: 1.8;
  margin-bottom: 24px;
  padding: 20px;
  background: #F5F7FC;
  border-radius: 12px;
  color: #1A1A2E;
}

/* 选项 */
.options {
  margin: 20px 0;
}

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
  user-select: none;
}

.option-item:hover {
  border-color: #8B93E8;
  background: rgba(91, 106, 191, 0.04);
  transform: translateX(4px);
}

.option-item.selected {
  border-color: #5B6ABF;
  background: rgba(91, 106, 191, 0.08);
}

.option-item.correct {
  border-color: #34C759;
  background: rgba(52, 199, 89, 0.08);
}

.option-item.wrong {
  border-color: #FF3B30;
  background: rgba(255, 59, 48, 0.06);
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

.option-item.correct .option-letter {
  background: #34C759;
  color: white;
}

.option-item.wrong .option-letter {
  background: #FF3B30;
  color: white;
}

.option-text {
  font-size: 15px;
  color: #1A1A2E;
  line-height: 1.5;
}

.bool-options {
  display: flex;
  gap: 16px;
}

.option-item.bool {
  flex: 1;
  justify-content: center;
  font-size: 16px;
  font-weight: 500;
  padding: 20px;
}

/* 操作按钮 */
.actions {
  margin: 24px 0;
  text-align: center;
}

.submit-btn, .next-btn {
  padding: 12px 48px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
}

/* 答案解析 */
.explanation {
  margin-top: 20px;
  padding: 20px;
  border-radius: 12px;
  border: 1px solid;
}

.correct-exp {
  background: rgba(52, 199, 89, 0.06);
  border-color: rgba(52, 199, 89, 0.2);
}

.wrong-exp {
  background: rgba(255, 59, 48, 0.04);
  border-color: rgba(255, 59, 48, 0.15);
}

.exp-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.exp-icon {
  font-size: 20px;
}

.exp-title {
  font-size: 16px;
  font-weight: 600;
  color: #1A1A2E;
}

.answer-info {
  margin: 12px 0;
  font-size: 14px;
  line-height: 1.8;
  color: #4A4A68;
}

.explanation-content {
  margin-top: 12px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.6);
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.8;
  color: #4A4A68;
}

.complete {
  padding: 40px 0;
}

/* 过渡动画 */
.slide-up-enter-active {
  animation: slideUp 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}

.chapter-tree :deep(.el-tree-node__content) {
  border-radius: 8px;
  margin: 2px 0;
  transition: background 0.2s;
}
</style>
