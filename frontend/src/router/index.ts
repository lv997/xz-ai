import { createRouter, createWebHashHistory } from "vue-router";

import TaskWorkspace from "@/views/TaskWorkspace.vue";

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: "/",
      name: "workspace",
      component: TaskWorkspace
    }
  ]
});

export default router;
