import { requestJson } from "@/api/http";
import type { TaskCreatePayload, TaskResponse } from "@/types/task";

export function createTask(payload: TaskCreatePayload): Promise<TaskResponse> {
  return requestJson<TaskResponse>("/tasks", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getTask(taskId: string): Promise<TaskResponse> {
  return requestJson<TaskResponse>(`/tasks/${taskId}`);
}
