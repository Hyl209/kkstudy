import * as fs from 'fs-extra';
import * as path from 'path';
import { app } from 'electron';
import { Question, Chapter, StudyRecord, WrongQuestion, QuestionFilters, DailyStats, ChapterStats, TotalStats } from '../shared/types';

interface DatabaseData {
  questions: Question[];
  chapters: Chapter[];
  records: StudyRecord[];
  wrongQuestions: WrongQuestion[];
}

export class DatabaseManager {
  private dataPath: string;
  private data: DatabaseData;

  constructor() {
    this.dataPath = path.join(app.getPath('userData'), 'data', 'kkstudy-data.json');
    this.data = {
      questions: [],
      chapters: [],
      records: [],
      wrongQuestions: []
    };
  }

  async init(): Promise<void> {
    try {
      // 确保目录存在
      await fs.ensureDir(path.dirname(this.dataPath));

      // 尝试加载现有数据
      if (await fs.pathExists(this.dataPath)) {
        this.data = await fs.readJson(this.dataPath);
      } else {
        // 加载默认题库
        const defaultQuestionsPath = path.join(__dirname, '../../../data/questions.json');
        if (await fs.pathExists(defaultQuestionsPath)) {
          const defaultData = await fs.readJson(defaultQuestionsPath);
          this.data.questions = defaultData.questions || [];
          this.data.chapters = defaultData.chapters || [];
        }
        await this.save();
      }
    } catch (error) {
      console.error('Database init error:', error);
    }
  }

  private async save(): Promise<void> {
    try {
      await fs.writeJson(this.dataPath, this.data, { spaces: 2 });
    } catch (error) {
      console.error('Database save error:', error);
    }
  }

  getQuestions(filters?: QuestionFilters): Question[] {
    let questions = [...this.data.questions];

    if (filters?.chapter_id) {
      questions = questions.filter(q => q.chapter_id === filters.chapter_id);
    }
    if (filters?.type) {
      questions = questions.filter(q => q.type === filters.type);
    }
    if (filters?.difficulty) {
      questions = questions.filter(q => q.difficulty === filters.difficulty);
    }
    if (filters?.keyword) {
      const keyword = filters.keyword.toLowerCase();
      questions = questions.filter(q => q.content.toLowerCase().includes(keyword));
    }

    return questions;
  }

  getRandomQuestions(count: number, chapterId?: number): Question[] {
    let questions = chapterId
      ? this.data.questions.filter(q => q.chapter_id === chapterId)
      : [...this.data.questions];

    // Fisher-Yates 洗牌算法
    for (let i = questions.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [questions[i], questions[j]] = [questions[j], questions[i]];
    }

    return questions.slice(0, count);
  }

  getChapters(): Chapter[] {
    return [...this.data.chapters];
  }

  async addRecord(record: Omit<StudyRecord, 'id' | 'created_at'>): Promise<void> {
    const maxId = this.data.records.reduce((max, r) => Math.max(max, r.id), 0);
    const newRecord: StudyRecord = {
      ...record,
      id: maxId + 1,
      created_at: new Date().toISOString()
    };
    this.data.records.push(newRecord);

    if (!record.is_correct) {
      await this.addWrongQuestion(record.question_id);
    }

    await this.save();
  }

  private async addWrongQuestion(questionId: number): Promise<void> {
    const existing = this.data.wrongQuestions.find(w => w.question_id === questionId);

    if (existing) {
      existing.wrong_count++;
      existing.last_wrong_at = new Date().toISOString();
      existing.is_mastered = false;
    } else {
      const question = this.data.questions.find(q => q.id === questionId);
      if (question) {
        const maxWrongId = this.data.wrongQuestions.reduce((max, w) => Math.max(max, w.id), 0);
        this.data.wrongQuestions.push({
          id: maxWrongId + 1,
          question_id: questionId,
          question,
          wrong_count: 1,
          last_wrong_at: new Date().toISOString(),
          is_mastered: false,
          mastered_at: null
        });
      }
    }
  }

  getWrongQuestions(filters?: { is_mastered?: boolean; chapter_id?: number }): WrongQuestion[] {
    let wrongQuestions = [...this.data.wrongQuestions];

    if (filters?.is_mastered !== undefined) {
      wrongQuestions = wrongQuestions.filter(w => w.is_mastered === filters.is_mastered);
    }
    if (filters?.chapter_id) {
      wrongQuestions = wrongQuestions.filter(w => w.question.chapter_id === filters.chapter_id);
    }

    return wrongQuestions;
  }

  async markAsMastered(questionId: number): Promise<void> {
    const wrongQuestion = this.data.wrongQuestions.find(w => w.question_id === questionId);
    if (wrongQuestion) {
      wrongQuestion.is_mastered = !wrongQuestion.is_mastered;
      wrongQuestion.mastered_at = wrongQuestion.is_mastered ? new Date().toISOString() : null;
      await this.save();
    }
  }

  getStats(params?: { startDate?: string; endDate?: string }): {
    daily: DailyStats[];
    chapter: ChapterStats[];
    total: TotalStats;
  } {
    let records = this.data.records;

    // 日期过滤
    if (params?.startDate || params?.endDate) {
      records = records.filter(r => {
        const date = r.created_at.split('T')[0];
        if (params.startDate && date < params.startDate) return false;
        if (params.endDate && date > params.endDate) return false;
        return true;
      });
    }

    // 总体统计
    const total: TotalStats = {
      total_questions: records.length,
      total_correct: records.filter(r => r.is_correct).length,
      total_wrong: records.filter(r => !r.is_correct).length,
      accuracy: records.length > 0
        ? Math.round(records.filter(r => r.is_correct).length / records.length * 100)
        : 0,
      study_days: new Set(records.map(r => r.created_at.split('T')[0])).size,
      total_time: records.reduce((sum, r) => sum + (r.time_spent || 0), 0)
    };

    // 每日统计
    const dailyMap = new Map<string, { count: number; correct: number; time: number }>();
    records.forEach(r => {
      const date = r.created_at.split('T')[0];
      const existing = dailyMap.get(date) || { count: 0, correct: 0, time: 0 };
      existing.count++;
      if (r.is_correct) existing.correct++;
      existing.time += r.time_spent || 0;
      dailyMap.set(date, existing);
    });

    const daily: DailyStats[] = Array.from(dailyMap.entries())
      .map(([date, stats]) => ({
        date,
        total_count: stats.count,
        correct_count: stats.correct,
        accuracy: Math.round(stats.correct / stats.count * 100),
        time_spent: stats.time
      }))
      .sort((a, b) => b.date.localeCompare(a.date))
      .slice(0, 30);

    // 章节统计
    const chapterMap = new Map<number, { total: number; correct: number }>();
    records.forEach(r => {
      const question = this.data.questions.find(q => q.id === r.question_id);
      if (question) {
        const existing = chapterMap.get(question.chapter_id) || { total: 0, correct: 0 };
        existing.total++;
        if (r.is_correct) existing.correct++;
        chapterMap.set(question.chapter_id, existing);
      }
    });

    const chapter: ChapterStats[] = Array.from(chapterMap.entries())
      .map(([chapterId, stats]) => {
        const chapterInfo = this.data.chapters.find(c => c.id === chapterId);
        return {
          chapter_id: chapterId,
          chapter_name: chapterInfo?.name || `章节${chapterId}`,
          total_count: stats.total,
          correct_count: stats.correct,
          accuracy: Math.round(stats.correct / stats.total * 100)
        };
      });

    return { daily, chapter, total };
  }
}
