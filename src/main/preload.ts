import { contextBridge, ipcRenderer } from 'electron';
import { Question, Chapter, StudyRecord, WrongQuestion, QuestionFilters, DailyStats, ChapterStats, TotalStats } from '../shared/types';

contextBridge.exposeInMainWorld('electronAPI', {
  // 题库操作
  getQuestions: (filters?: QuestionFilters): Promise<Question[]> =>
    ipcRenderer.invoke('get-questions', filters),

  getRandomQuestions: (count: number, chapterId?: number): Promise<Question[]> =>
    ipcRenderer.invoke('get-random-questions', { count, chapterId }),

  // 章节操作
  getChapters: (): Promise<Chapter[]> =>
    ipcRenderer.invoke('get-chapters'),

  // 学习记录
  addRecord: (record: Omit<StudyRecord, 'id' | 'created_at'>): Promise<void> =>
    ipcRenderer.invoke('add-record', record),

  getStats: (params?: { startDate?: string; endDate?: string }): Promise<{
    daily: DailyStats[];
    chapter: ChapterStats[];
    total: TotalStats;
  }> => ipcRenderer.invoke('get-stats', params),

  // 错题管理
  getWrongQuestions: (filters?: { is_mastered?: boolean; chapter_id?: number }): Promise<WrongQuestion[]> =>
    ipcRenderer.invoke('get-wrong-questions', filters),

  markAsMastered: (questionId: number): Promise<void> =>
    ipcRenderer.invoke('mark-as-mastered', questionId),
});
