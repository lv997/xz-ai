<script setup lang="ts">
import { computed, ref } from "vue";
import { ElMessage } from "element-plus";

import { buildApiUrl } from "@/api/http";
import { createTask, getTask } from "@/api/tasks";
import type { TaskResponse } from "@/types/task";

const taskType = ref("example");
const inputParams = ref('{"text":"hello"}');
const taskId = ref("");
const task = ref<TaskResponse | null>(null);
const loading = ref(false);

const downloadUrl = computed(() => {
  if (!task.value || task.value.status !== "success" || !task.value.result_file) {
    return null;
  }
  return buildApiUrl(`/tasks/${task.value.task_id}/download`);
});

const statusType = computed(() => {
  switch (task.value?.status) {
    case "success":
      return "success";
    case "failed":
      return "danger";
    case "running":
      return "warning";
    default:
      return "info";
  }
});

function parseInputParams(): Record<string, unknown> | null {
  try {
    const parsed = JSON.parse(inputParams.value);
    if (parsed === null || Array.isArray(parsed) || typeof parsed !== "object") {
      throw new Error("输入参数必须是 JSON object");
    }
    return parsed as Record<string, unknown>;
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "输入参数不是有效 JSON");
    return null;
  }
}

async function handleCreateTask() {
  const params = parseInputParams();
  if (!params) {
    return;
  }

  loading.value = true;
  try {
    task.value = await createTask({
      type: taskType.value,
      input_params: params
    });
    taskId.value = task.value.task_id;
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "创建任务失败");
  } finally {
    loading.value = false;
  }
}

async function handleQueryTask() {
  if (!taskId.value) {
    ElMessage.warning("请输入 task_id");
    return;
  }

  loading.value = true;
  try {
    task.value = await getTask(taskId.value);
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "查询任务失败");
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <main class="page">
    <section class="workspace">
      <div class="header">
        <div>
          <p class="eyebrow">XZ AI</p>
          <h1>跨境电商 AI 工具台</h1>
        </div>
        <el-tag type="info">Agent First</el-tag>
      </div>

      <div class="grid">
        <section class="panel">
          <h2>创建异步任务</h2>
          <el-form label-position="top">
            <el-form-item label="任务类型">
              <el-input v-model="taskType" />
            </el-form-item>
            <el-form-item label="输入参数 JSON">
              <el-input v-model="inputParams" type="textarea" :rows="8" />
            </el-form-item>
            <el-button type="primary" :loading="loading" @click="handleCreateTask">
              创建任务
            </el-button>
          </el-form>
        </section>

        <section class="panel">
          <h2>查询任务状态</h2>
          <el-input v-model="taskId" placeholder="task_id">
            <template #append>
              <el-button :loading="loading" @click="handleQueryTask">查询</el-button>
            </template>
          </el-input>

          <div v-if="task" class="task">
            <div class="task-status">
              <el-tag :type="statusType">{{ task.status }}</el-tag>
              <el-progress :percentage="task.progress" :stroke-width="8" />
            </div>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="task_id">{{ task.task_id }}</el-descriptions-item>
              <el-descriptions-item label="type">{{ task.type }}</el-descriptions-item>
              <el-descriptions-item label="result_file">{{ task.result_file || "-" }}</el-descriptions-item>
              <el-descriptions-item label="download">
                <el-button v-if="downloadUrl" tag="a" :href="downloadUrl" size="small">下载结果</el-button>
                <span v-else>-</span>
              </el-descriptions-item>
              <el-descriptions-item label="error_msg">{{ task.error_msg || "-" }}</el-descriptions-item>
            </el-descriptions>
          </div>
        </section>
      </div>
    </section>
  </main>
</template>
