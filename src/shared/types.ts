// 题目类型
export type QuestionType = 'single' | 'multiple' | 'boolean' | 'blank' | 'essay';

// 题目
export interface Question {
  id: number;
  type: QuestionType;
  chapter_id: number;
  content: string;
  options: string[] | null;
  answer: string | string[];
  explanation: string | null;
  difficulty: number;
  tags: string[];
  created_at: string;
}

// 章节
export interface Chapter {
  id: number;
  name: string;
  parent_id: number | null;
  sort_order: number;
  description: string | null;
  children?: Chapter[];
}

// 题目筛选
export interface QuestionFilters {
  chapter_id?: number;
  type?: QuestionType;
  difficulty?: number;
  tags?: string[];
  keyword?: string;
}

// 学习记录
export interface StudyRecord {
  id: number;
  question_id: number;
  user_answer: string | string[];
  is_correct: boolean;
  mode: 'practice' | 'exam' | 'random' | 'wrong';
  time_spent: number;
  created_at: string;
}

// 错题
export interface WrongQuestion {
  id: number;
  question_id: number;
  question: Question;
  wrong_count: number;
  last_wrong_at: string;
  is_mastered: boolean;
  mastered_at: string | null;
}

// 每日统计
export interface DailyStats {
  date: string;
  total_count: number;
  correct_count: number;
  accuracy: number;
  time_spent: number;
}

// 章节统计
export interface ChapterStats {
  chapter_id: number;
  chapter_name: string;
  total_count: number;
  correct_count: number;
  accuracy: number;
}

// 总体统计
export interface TotalStats {
  total_questions: number;
  total_correct: number;
  total_wrong: number;
  accuracy: number;
  study_days: number;
  total_time: number;
}

// 应用配置
export interface AppConfig {
  theme: 'light' | 'dark';
  fontSize: number;
  autoNext: boolean;
  showAnswerImmediately: boolean;
  examDuration: number;
  practiceCount: number;
  lastChapter: number | null;
  lastPosition: number;
}

// 考试配置
export interface ExamConfig {
  questionCount: number;
  duration: number;
  chapterIds?: number[];
  types?: QuestionType[];
}

// 考试结果
export interface ExamResult {
  totalQuestions: number;
  correctCount: number;
  wrongCount: number;
  accuracy: number;
  timeSpent: number;
  details: {
    questionId: number;
    userAnswer: string | string[];
    correctAnswer: string | string[];
    isCorrect: boolean;
  }[];
}
