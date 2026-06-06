<template>
  <div class="game animate-fade-in-up">
    <el-card class="game-main-card">
      <template #header>
        <div class="game-header">
          <span>🎮 答题小游戏</span>
          <el-tag :type="gameMode === 'timed' ? 'danger' : 'success'">
            {{ gameMode === 'timed' ? '⏱️ 限时模式' : '🎯 挑战模式' }}
          </el-tag>
        </div>
      </template>

      <!-- 游戏选择 -->
      <div v-if="!gameStarted" class="game-select">
        <h3>选择游戏模式</h3>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-card shadow="hover" class="mode-card" @click="startGame('timed')">
              <div class="mode-icon">⏱️</div>
              <h4>限时挑战</h4>
              <p>60秒内答对尽可能多的题</p>
              <div class="mode-rules">
                <div>• 每题10秒限时</div>
                <div>• 答对+10分</div>
                <div>• 答错-5分</div>
                <div>• 连续答对有奖励</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover" class="mode-card" @click="startGame('streak')">
              <div class="mode-icon">🎯</div>
              <h4>连胜挑战</h4>
              <p>看你能连续答对多少题</p>
              <div class="mode-rules">
                <div>• 无时间限制</div>
                <div>• 答对继续</div>
                <div>• 答错结束</div>
                <div>• 挑战最高连胜</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" style="margin-top: 20px">
          <el-col :span="12">
            <el-card shadow="hover" class="mode-card" @click="startGame('survival')">
              <div class="mode-icon">💪</div>
              <h4>生存模式</h4>
              <p>3条命，看你能走多远</p>
              <div class="mode-rules">
                <div>• 初始3条命</div>
                <div>• 答错扣1命</div>
                <div>• 每5题加1命</div>
                <div>• 生命归零结束</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover" class="mode-card" @click="startGame('zen')">
              <div class="mode-icon">🧘</div>
              <h4>禅意模式</h4>
              <p>轻松答题，无压力</p>
              <div class="mode-rules">
                <div>• 无时间限制</div>
                <div>• 无分数计算</div>
                <div>• 专注学习</div>
                <div>• 随时退出</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 历史记录 -->
        <div class="history-section">
          <h4>🏆 最佳记录</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="限时挑战最高分">{{ bestScores.timed }}</el-descriptions-item>
            <el-descriptions-item label="连胜挑战最高">{{ bestScores.streak }}题</el-descriptions-item>
            <el-descriptions-item label="生存模式最高">{{ bestScores.survival }}题</el-descriptions-item>
            <el-descriptions-item label="总答题数">{{ totalGames }}题</el-descriptions-item>
          </el-descriptions>
        </div>
      </div>

      <!-- 游戏进行中 -->
      <div v-if="gameStarted && !gameOver" class="game-play">
        <!-- 游戏状态栏 -->
        <div class="game-status">
          <div class="status-item" v-if="gameMode === 'timed'">
            <span class="status-icon">⏱️</span>
            <span class="status-value" :class="{ 'urgent': timeLeft <= 10 }">{{ timeLeft }}秒</span>
          </div>
          <div class="status-item" v-if="gameMode === 'streak'">
            <span class="status-icon">🔥</span>
            <span class="status-value">连胜: {{ streak }}题</span>
          </div>
          <div class="status-item" v-if="gameMode === 'survival'">
            <span class="status-icon">❤️</span>
            <span class="status-value">{{ '❤️'.repeat(lives) }}</span>
          </div>
          <div class="status-item">
            <span class="status-icon">⭐</span>
            <span class="status-value">得分: {{ score }}</span>
          </div>
          <div class="status-item">
            <span class="status-icon">📊</span>
            <span class="status-value">第{{ questionCount }}题</span>
          </div>
        </div>

        <!-- 连击提示 -->
        <div v-if="combo >= 3" class="combo-display">
          <span class="combo-text">🔥 {{ combo }}连击！</span>
        </div>

        <!-- 题目 -->
        <div v-if="currentQuestion" class="question-area">
          <div class="question-header">
            <el-tag :type="getTagType(currentQuestion.type)" size="small">
              {{ getTypeName(currentQuestion.type) }}
            </el-tag>
            <el-tag type="info" size="small">{{ currentQuestion.tags[0] || '综合' }}</el-tag>
          </div>

          <div class="question-content">
            {{ currentQuestion.content }}
          </div>

          <!-- 选项 -->
          <div class="options">
            <!-- 单选题 -->
            <div v-if="currentQuestion.type === 'single'">
              <div
                v-for="(option, index) in shuffledOptions"
                :key="index"
                class="option-item"
                :class="{
                  'selected': userAnswer === option.charAt(0),
                  'correct': answered && option.charAt(0) === correctLetter,
                  'wrong': answered && userAnswer === option.charAt(0) && option.charAt(0) !== correctLetter
                }"
                @click="selectOption(option.charAt(0))"
              >
                {{ option }}
              </div>
            </div>

            <!-- 多选题 -->
            <div v-if="currentQuestion.type === 'multiple'">
              <div
                v-for="(option, index) in shuffledOptions"
                :key="index"
                class="option-item"
                :class="{
                  'selected': userAnswerMulti.includes(option.charAt(0)),
                  'correct': answered && currentQuestion.answer.includes(option.charAt(0)),
                  'wrong': answered && userAnswerMulti.includes(option.charAt(0)) && !currentQuestion.answer.includes(option.charAt(0))
                }"
                @click="toggleOption(option.charAt(0))"
              >
                {{ option }}
              </div>
            </div>

            <!-- 判断题 -->
            <div v-if="currentQuestion.type === 'boolean'">
              <div
                class="option-item"
                :class="{
                  'selected': userAnswer === '正确',
                  'correct': answered && currentQuestion.answer === '正确',
                  'wrong': answered && userAnswer === '正确' && currentQuestion.answer !== '正确'
                }"
                @click="selectOption('正确')"
              >
                ✅ 正确
              </div>
              <div
                class="option-item"
                :class="{
                  'selected': userAnswer === '错误',
                  'correct': answered && currentQuestion.answer === '错误',
                  'wrong': answered && userAnswer === '错误' && currentQuestion.answer !== '错误'
                }"
                @click="selectOption('错误')"
              >
                ❌ 错误
              </div>
            </div>

            <!-- 填空题 -->
            <div v-if="currentQuestion.type === 'blank'">
              <el-input
                v-model="userAnswer"
                placeholder="请输入答案"
                :disabled="answered"
                @keyup.enter="submitAnswer"
              />
            </div>
          </div>

          <!-- 提交按钮 -->
          <div class="submit-area">
            <el-button
              v-if="!answered"
              type="primary"
              size="large"
              @click="submitAnswer"
              :disabled="!canSubmit"
            >
              提交答案
            </el-button>
            <el-button
              v-if="answered"
              type="success"
              size="large"
              @click="nextQuestion"
            >
              下一题
            </el-button>
          </div>

          <!-- 答案解析 -->
          <div v-if="answered" class="explanation">
            <el-alert
              :title="isCorrect ? '✅ 回答正确！' : '❌ 回答错误'"
              :type="isCorrect ? 'success' : 'error'"
              show-icon
              :closable="false"
            />
            <div class="answer-info">
              <p><strong>正确答案：</strong>{{ correctAnswerDisplay }}</p>
              <p v-if="currentQuestion.explanation"><strong>解析：</strong>{{ currentQuestion.explanation }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 游戏结束 -->
      <div v-if="gameOver" class="game-over">
        <el-result
          :icon="gameResult.icon"
          :title="gameResult.title"
          :sub-title="gameResult.subtitle"
        >
          <template #extra>
            <div class="result-stats">
              <el-row :gutter="20">
                <el-col :span="8">
                  <el-statistic title="得分" :value="score" />
                </el-col>
                <el-col :span="8">
                  <el-statistic title="答对" :value="correctCount" suffix="题" />
                </el-col>
                <el-col :span="8">
                  <el-statistic title="正确率" :value="accuracy" suffix="%" />
                </el-col>
              </el-row>
            </div>

            <div class="result-actions">
              <el-button type="primary" @click="restartGame">再来一局</el-button>
              <el-button @click="backToMenu">返回菜单</el-button>
            </div>
          </template>
        </el-result>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import { Question, QuestionType } from '../types';

// 游戏状态
const gameStarted = ref(false);
const gameOver = ref(false);
const gameMode = ref<'timed' | 'streak' | 'survival' | 'zen'>('timed');

// 题目相关
const questions = ref<Question[]>([]);
const currentQuestionIndex = ref(0);
const userAnswer = ref('');
const userAnswerMulti = ref<string[]>([]);
const answered = ref(false);
const isCorrect = ref(false);

// 游戏数据
const score = ref(0);
const streak = ref(0);
const combo = ref(0);
const lives = ref(3);
const timeLeft = ref(60);
const questionCount = ref(0);
const correctCount = ref(0);

// 历史记录
const bestScores = ref({
  timed: 0,
  streak: 0,
  survival: 0
});
const totalGames = ref(0);

let timer: number | null = null;

const currentQuestion = computed(() => questions.value[currentQuestionIndex.value]);

// 当前题目的打乱后选项（缓存，避免重复打乱）
const shuffledOptions = ref<string[]>([]);

// 正确答案在打乱后选项中的字母
const correctLetter = ref('');

// 打乱选项的函数
function shuffleCurrentOptions() {
  if (currentQuestion.value && currentQuestion.value.options) {
    const options = [...currentQuestion.value.options];
    // Fisher-Yates 洗牌
    for (let i = options.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [options[i], options[j]] = [options[j], options[i]];
    }
    // 重新分配A/B/C/D
    shuffledOptions.value = options.map((opt, idx) => {
      const content = opt.substring(3); // 去掉原来的"A. "前缀
      return `${String.fromCharCode(65 + idx)}. ${content}`;
    });

    // 计算正确答案在打乱后选项中的位置
    const correct = currentQuestion.value.answer;
    if (typeof correct === 'string' && correct.length === 1 && correct >= 'A' && correct <= 'D') {
      const correctIndex = correct.charCodeAt(0) - 65;
      const correctContent = currentQuestion.value.options[correctIndex]?.substring(3) || '';
      const foundIndex = shuffledOptions.value.findIndex(opt => opt.substring(3) === correctContent);
      correctLetter.value = foundIndex >= 0 ? String.fromCharCode(65 + foundIndex) : String(correct);
    } else {
      correctLetter.value = String(correct);
    }
  } else {
    shuffledOptions.value = [];
    correctLetter.value = '';
  }
  correctAnswerDisplay.value = '';
}

// 当题目变化时，重新打乱选项
watch(currentQuestionIndex, () => {
  shuffleCurrentOptions();
});

const canSubmit = computed(() => {
  if (!currentQuestion.value) return false;
  if (currentQuestion.value.type === 'multiple') return userAnswerMulti.value.length > 0;
  return userAnswer.value !== '';
});

const correctAnswerDisplay = ref('');

// 当题目变化时，重置正确答案显示
watch(currentQuestionIndex, () => {
  correctAnswerDisplay.value = '';
});

const accuracy = computed(() => {
  if (questionCount.value === 0) return 0;
  return Math.round((correctCount.value / questionCount.value) * 100);
});

const gameResult = computed(() => {
  if (gameMode.value === 'timed') {
    return {
      icon: score.value >= 100 ? 'success' : 'info',
      title: score.value >= 100 ? '🎉 太棒了！' : '⏱️ 时间到！',
      subtitle: `最终得分: ${score.value}分`
    };
  } else if (gameMode.value === 'streak') {
    return {
      icon: streak.value >= 10 ? 'success' : 'info',
      title: streak.value >= 10 ? '🔥 连胜王！' : '💔 连胜结束',
      subtitle: `连续答对: ${streak.value}题`
    };
  } else if (gameMode.value === 'survival') {
    return {
      icon: questionCount.value >= 20 ? 'success' : 'info',
      title: questionCount.value >= 20 ? '💪 生存之王！' : '💀 游戏结束',
      subtitle: `共答对: ${correctCount.value}题`
    };
  }
  return { icon: 'info', title: '游戏结束', subtitle: '' };
});

function getTagType(type: QuestionType) {
  const types: Record<QuestionType, string> = {
    single: '',
    multiple: 'success',
    boolean: 'warning',
    blank: 'info',
    essay: 'danger'
  };
  return types[type] || '';
}

function getTypeName(type: QuestionType) {
  const names: Record<QuestionType, string> = {
    single: '单选题',
    multiple: '多选题',
    boolean: '判断题',
    blank: '填空题',
    essay: '简答题'
  };
  return names[type] || '';
}

async function loadQuestions() {
  try {
    const response = await fetch('/data/questions.json');
    const data = await response.json();
    let allQuestions = data.questions || [];

    // 过滤掉简答题（游戏中无输入UI）和限时模式只保留单选/判断
    allQuestions = allQuestions.filter(q => q.type !== 'essay');
    if (gameMode.value === 'timed') {
      allQuestions = allQuestions.filter(q => q.type === 'single' || q.type === 'boolean');
    }

    questions.value = allQuestions;
  } catch (error) {
    console.error('Failed to load questions:', error);
    questions.value = [];
  }
}

function shuffleArray<T>(array: T[]): T[] {
  const newArray = [...array];
  for (let i = newArray.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [newArray[i], newArray[j]] = [newArray[j], newArray[i]];
  }
  return newArray;
}

async function startGame(mode: 'timed' | 'streak' | 'survival' | 'zen') {
  gameMode.value = mode;
  gameStarted.value = true;
  gameOver.value = false;

  // 重置游戏状态
  score.value = 0;
  streak.value = 0;
  combo.value = 0;
  lives.value = 3;
  timeLeft.value = 60;
  questionCount.value = 0;
  correctCount.value = 0;

  // 加载并打乱题目
  await loadQuestions();
  questions.value = shuffleArray(questions.value);
  currentQuestionIndex.value = 0;

  // 打乱第一题的选项
  shuffleCurrentOptions();

  // 开始计时（限时模式）
  if (mode === 'timed') {
    startTimer();
  }

  // 保存游戏记录
  totalGames.value++;
  localStorage.setItem('gameTotalGames', totalGames.value.toString());
}

function startTimer() {
  timer = window.setInterval(() => {
    timeLeft.value--;
    if (timeLeft.value <= 0) {
      endGame();
    }
  }, 1000);
}

function stopTimer() {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

function selectOption(optionLetter: string) {
  if (answered.value) return;
  userAnswer.value = optionLetter;
}

function toggleOption(optionLetter: string) {
  if (answered.value) return;
  const index = userAnswerMulti.value.indexOf(optionLetter);
  if (index > -1) {
    userAnswerMulti.value.splice(index, 1);
  } else {
    userAnswerMulti.value.push(optionLetter);
  }
}

function submitAnswer() {
  if (!currentQuestion.value || answered.value) return;

  answered.value = true;
  questionCount.value++;

  const correct = currentQuestion.value.answer;

  // 判断答案是否正确
  if (currentQuestion.value.type === 'boolean') {
    // 判断题：直接比较
    isCorrect.value = userAnswer.value === correct;
  } else if (currentQuestion.value.type === 'multiple') {
    const correctArr = Array.isArray(correct) ? correct : [correct];
    isCorrect.value = userAnswerMulti.value.sort().join(',') === correctArr.sort().join(',');
  } else if (currentQuestion.value.type === 'blank') {
    // 填空题模糊匹配
    isCorrect.value = userAnswer.value.trim() === (typeof correct === 'string' ? correct : correct[0]);
  } else {
    // 单选题：比较用户选择的字母和正确答案的字母（已转换为打乱后的位置）
    isCorrect.value = userAnswer.value === correctLetter.value;
  }

  // 设置正确答案显示
  if (currentQuestion.value.type === 'boolean') {
    correctAnswerDisplay.value = String(correct);
  } else if (currentQuestion.value.type === 'blank') {
    correctAnswerDisplay.value = typeof correct === 'string' ? correct : correct[0];
  } else if (currentQuestion.value.type === 'multiple') {
    correctAnswerDisplay.value = Array.isArray(correct) ? correct.join(', ') : correct;
  } else {
    // 单选题
    correctAnswerDisplay.value = correctLetter.value + '. ' +
      (shuffledOptions.value.find(opt => opt.charAt(0) === correctLetter.value)?.substring(3) || '');
  }

  // 更新分数和状态
  if (isCorrect.value) {
    correctCount.value++;
    streak.value++;
    combo.value++;

    // 计算得分
    let points = 10;
    if (combo.value >= 5) points = 15; // 5连击以上加成
    if (combo.value >= 10) points = 20; // 10连击以上加成
    score.value += points;

    // 生存模式：每5题加1命
    if (gameMode.value === 'survival' && questionCount.value % 5 === 0) {
      lives.value = Math.min(lives.value + 1, 5);
    }
  } else {
    streak.value = 0;
    combo.value = 0;

    // 扣分
    if (gameMode.value === 'timed') {
      score.value = Math.max(0, score.value - 5);
    }

    // 连胜模式：答错直接结束
    if (gameMode.value === 'streak') {
      setTimeout(() => endGame(), 1000);
    }

    // 生存模式：扣命
    if (gameMode.value === 'survival') {
      lives.value--;
      if (lives.value <= 0) {
        setTimeout(() => endGame(), 1000);
      }
    }
  }
}

function nextQuestion() {
  currentQuestionIndex.value++;
  answered.value = false;
  isCorrect.value = false;
  userAnswer.value = '';
  userAnswerMulti.value = [];

  // 检查是否还有题目
  if (currentQuestionIndex.value >= questions.value.length) {
    // 重新打乱题目
    questions.value = shuffleArray(questions.value);
    currentQuestionIndex.value = 0;
  }
}

function endGame() {
  stopTimer();
  gameOver.value = true;
  gameStarted.value = false;

  // 更新最佳记录
  if (gameMode.value === 'timed' && score.value > bestScores.value.timed) {
    bestScores.value.timed = score.value;
    localStorage.setItem('gameBestTimed', score.value.toString());
  } else if (gameMode.value === 'streak' && streak.value > bestScores.value.streak) {
    bestScores.value.streak = streak.value;
    localStorage.setItem('gameBestStreak', streak.value.toString());
  } else if (gameMode.value === 'survival' && questionCount.value > bestScores.value.survival) {
    bestScores.value.survival = questionCount.value;
    localStorage.setItem('gameBestSurvival', questionCount.value.toString());
  }
}

function restartGame() {
  startGame(gameMode.value);
}

function backToMenu() {
  gameStarted.value = false;
  gameOver.value = false;
}

onMounted(() => {
  // 加载历史记录
  bestScores.value.timed = parseInt(localStorage.getItem('gameBestTimed') || '0');
  bestScores.value.streak = parseInt(localStorage.getItem('gameBestStreak') || '0');
  bestScores.value.survival = parseInt(localStorage.getItem('gameBestSurvival') || '0');
  totalGames.value = parseInt(localStorage.getItem('gameTotalGames') || '0');
});

onUnmounted(() => {
  stopTimer();
});
</script>

<style scoped>
.game-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.game-select {
  padding: 20px 0;
}

.game-select h3 {
  text-align: center;
  margin-bottom: 24px;
  font-size: 22px;
  font-weight: 700;
  color: #1A1A2E;
}

.mode-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  height: 100%;
  border-radius: 16px;
}

.mode-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 36px rgba(91, 106, 191, 0.15);
}

.mode-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.mode-card h4 {
  margin: 10px 0;
  font-size: 18px;
  font-weight: 600;
  color: #1A1A2E;
}

.mode-card p {
  color: #8E8E9F;
  margin-bottom: 14px;
  font-size: 14px;
}

.mode-rules {
  text-align: left;
  font-size: 13px;
  color: #4A4A68;
  line-height: 1.9;
  padding: 12px;
  background: #F5F7FC;
  border-radius: 10px;
}

.history-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #E5E7F0;
}

.history-section h4 {
  margin-bottom: 16px;
  font-size: 16px;
  font-weight: 600;
  color: #1A1A2E;
}

.game-status {
  display: flex;
  justify-content: space-around;
  padding: 18px;
  background: linear-gradient(135deg, #5B6ABF 0%, #8B93E8 100%);
  border-radius: 14px;
  margin-bottom: 24px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: white;
}

.status-icon { font-size: 20px; }

.status-value {
  font-size: 18px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.status-value.urgent {
  color: #ff6b6b;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.combo-display {
  text-align: center;
  margin-bottom: 16px;
}

.combo-text {
  font-size: 24px;
  font-weight: 700;
  color: #FF9500;
  animation: bounce 0.5s;
}

@keyframes bounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

.question-area {
  max-width: 800px;
  margin: 0 auto;
}

.question-header {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.question-content {
  font-size: 16px;
  line-height: 1.8;
  padding: 20px;
  background: #F5F7FC;
  border-radius: 12px;
  margin-bottom: 20px;
  color: #1A1A2E;
}

.options { margin-bottom: 20px; }

.option-item {
  padding: 14px 18px;
  margin-bottom: 10px;
  border: 2px solid #E5E7F0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
  font-size: 15px;
  color: #1A1A2E;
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

.submit-area {
  text-align: center;
  margin: 20px 0;
}

.explanation {
  margin-top: 20px;
  padding: 18px;
  background: #F5F7FC;
  border-radius: 12px;
}

.answer-info {
  margin-top: 14px;
}

.answer-info p {
  margin: 8px 0;
  line-height: 1.7;
  font-size: 14px;
  color: #4A4A68;
}

.game-over {
  padding: 40px 0;
}

.result-stats {
  margin: 30px 0;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 20px;
}
</style>
