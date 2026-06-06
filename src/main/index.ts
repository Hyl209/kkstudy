import { app, BrowserWindow, ipcMain } from 'electron';
import path from 'path';
import { DatabaseManager } from './database';

let mainWindow: BrowserWindow | null = null;
let db: DatabaseManager | null = null;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 1000,
    minHeight: 700,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js')
    }
  });

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../renderer/index.html'));
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

async function initDatabase() {
  db = new DatabaseManager();
  await db.init();
}

app.whenReady().then(async () => {
  await initDatabase();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// IPC处理
ipcMain.handle('get-questions', async (event, filters) => {
  return db?.getQuestions(filters) || [];
});

ipcMain.handle('get-random-questions', async (event, params) => {
  return db?.getRandomQuestions(params.count, params.chapterId) || [];
});

ipcMain.handle('get-chapters', async () => {
  return db?.getChapters() || [];
});

ipcMain.handle('add-record', async (event, record) => {
  return db?.addRecord(record);
});

ipcMain.handle('get-stats', async (event, params) => {
  return db?.getStats(params);
});

ipcMain.handle('get-wrong-questions', async (event, filters) => {
  return db?.getWrongQuestions(filters) || [];
});

ipcMain.handle('mark-as-mastered', async (event, questionId) => {
  return db?.markAsMastered(questionId);
});
