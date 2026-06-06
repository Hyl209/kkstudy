import { createRouter, createWebHashHistory } from 'vue-router';
import Home from '../views/Home.vue';
import Practice from '../views/Practice.vue';
import Exam from '../views/Exam.vue';
import Game from '../views/Game.vue';
import WrongBook from '../views/WrongBook.vue';
import Stats from '../views/Stats.vue';

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      name: 'Home',
      component: Home
    },
    {
      path: '/practice',
      name: 'Practice',
      component: Practice
    },
    {
      path: '/exam',
      name: 'Exam',
      component: Exam
    },
    {
      path: '/game',
      name: 'Game',
      component: Game
    },
    {
      path: '/wrong',
      name: 'WrongBook',
      component: WrongBook
    },
    {
      path: '/stats',
      name: 'Stats',
      component: Stats
    }
  ]
});

export default router;
