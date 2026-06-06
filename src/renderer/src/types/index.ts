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

// Electron API
export interface ElectronAPI {
  getQuestions: (filters?: any) => Promise<Question[]>;
  getRandomQuestions: (count: number, chapterId?: number) => Promise<Question[]>;
  getChapters: () => Promise<Chapter[]>;
  addRecord: (record: any) => Promise<void>;
  getStats: (params?: any) => Promise<any>;
  getWrongQuestions: (filters?: any) => Promise<WrongQuestion[]>;
  markAsMastered: (questionId: number) => Promise<void>;
}

declare global {
  interface Window {
    electronAPI: ElectronAPI;
  }
}
