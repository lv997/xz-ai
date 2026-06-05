export type TaskStatus = "pending" | "running" | "success" | "failed" | "cancelled";

export interface TaskCreatePayload {
  type: string;
  input_params: Record<string, unknown>;
  prompt_key?: string | null;
}

export interface TaskResponse {
  task_id: string;
  type: string;
  status: TaskStatus;
  progress: number;
  result_file?: string | null;
  error_msg?: string | null;
}
