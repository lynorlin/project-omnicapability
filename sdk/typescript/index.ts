export interface ToolSummary {
  tool_id: string;
  name: string;
  version: string;
  category: string;
  subcategory: string;
  description: string;
  capability_type: "native" | "connector" | "composite";
  implementation_status: string;
  verification_status: string;
  verified_countable: boolean;
  cost_classification: string;
  security_classification: string;
  permissions: string[];
  input_schema: Record<string, unknown>;
  output_schema: Record<string, unknown>;
  score: number;
}

export interface ExecutionResponse {
  tool_id: string;
  status: "success" | "error" | "denied";
  output: Record<string, unknown> | null;
  error: string | null;
  duration_ms: number;
  cache_hit: boolean;
  cost_classification: string;
  trace_id: string;
}

export interface WorkflowRunResponse {
  run_id: string;
  workflow_id: string;
  status: "completed" | "failed" | "awaiting_approval";
  step_statuses: Record<string, string>;
  step_outputs: Record<string, unknown>;
  error: string | null;
  checkpoint_path: string | null;
}

export class OmniHttpClient {
  private readonly baseUrl: string;

  constructor(baseUrl = "http://127.0.0.1:8420") {
    this.baseUrl = baseUrl.replace(/\/+$/, "");
  }

  async searchTools(
    query: string,
    options?: { category?: string; verifiedOnly?: boolean; limit?: number }
  ): Promise<{ count: number; tools: ToolSummary[] }> {
    const params = new URLSearchParams({ q: query });
    if (options?.category) params.set("category", options.category);
    if (options?.verifiedOnly) params.set("verified_only", "true");
    if (options?.limit) params.set("limit", String(options.limit));
    const res = await fetch(`${this.baseUrl}/api/tools?${params.toString()}`);
    if (!res.ok) throw new Error(`searchTools failed: HTTP ${res.status}`);
    return (await res.json()) as { count: number; tools: ToolSummary[] };
  }

  async getTool(toolId: string): Promise<ToolSummary> {
    const res = await fetch(`${this.baseUrl}/api/tools/${encodeURIComponent(toolId)}`);
    if (!res.ok) throw new Error(`getTool failed: HTTP ${res.status}`);
    return (await res.json()) as ToolSummary;
  }

  async runTool(
    toolId: string,
    args: Record<string, unknown> = {}
  ): Promise<ExecutionResponse> {
    const res = await fetch(`${this.baseUrl}/api/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tool_id: toolId, arguments: args }),
    });
    if (!res.ok) throw new Error(`runTool failed: HTTP ${res.status}`);
    return (await res.json()) as ExecutionResponse;
  }

  async runWorkflow(
    workflow: Record<string, unknown>,
    inputs: Record<string, unknown> = {},
    approvedSteps: string[] = []
  ): Promise<WorkflowRunResponse> {
    const res = await fetch(`${this.baseUrl}/api/workflow/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workflow, inputs, approved_steps: approvedSteps }),
    });
    if (!res.ok) throw new Error(`runWorkflow failed: HTTP ${res.status}`);
    return (await res.json()) as WorkflowRunResponse;
  }

  async planObjective(objective: string, category?: string): Promise<Record<string, unknown>> {
    const params = new URLSearchParams({ objective });
    if (category) params.set("category", category);
    const res = await fetch(`${this.baseUrl}/api/plan?${params.toString()}`);
    if (!res.ok) throw new Error(`planObjective failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async sendFeedback(toolId: string, query: string, rating: -1 | 0 | 1, note = ""): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tool_id: toolId, query, rating, note }),
    });
    if (!res.ok) throw new Error(`sendFeedback failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async listBundles(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/bundles`);
    if (!res.ok) throw new Error(`listBundles failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async getStats(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/stats`);
    if (!res.ok) throw new Error(`getStats failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async getAudit(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/audit`);
    if (!res.ok) throw new Error(`getAudit failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async getDoctor(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/doctor`);
    if (!res.ok) throw new Error(`getDoctor failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async getConnectClients(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/connect/clients`);
    if (!res.ok) throw new Error(`getConnectClients failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async getConnectSnippet(
    target: string,
    options?: { transport?: "stdio" | "http"; url?: string; portable?: boolean }
  ): Promise<Record<string, unknown>> {
    const params = new URLSearchParams({ target });
    if (options?.transport) params.set("transport", options.transport);
    if (options?.url) params.set("url", options.url);
    if (options?.portable) params.set("portable", "true");
    const res = await fetch(`${this.baseUrl}/api/connect/snippet?${params.toString()}`);
    if (!res.ok) throw new Error(`getConnectSnippet failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async verifyMcpConnection(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/api/connect/verify`, { method: "POST" });
    if (!res.ok) throw new Error(`verifyMcpConnection failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }

  async callMcp(
    method: string,
    params: Record<string, unknown> = {},
    id: number | string = 1
  ): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/mcp`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id, method, params }),
    });
    if (!res.ok) throw new Error(`callMcp failed: HTTP ${res.status}`);
    return (await res.json()) as Record<string, unknown>;
  }
}
