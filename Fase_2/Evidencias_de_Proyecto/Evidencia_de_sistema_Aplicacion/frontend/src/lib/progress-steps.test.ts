import { describe, expect, it } from "vitest";
import type { DossierProgressStatus, DossierStageProgressEntry } from "@/lib/dossier-api";
import { elapsedSeconds, formatElapsed, summarizeStages } from "@/lib/progress-steps";

// CHORE-2026-11-30-02: el resumen «paso X de N» y el tiempo salen solo de los
// datos que ya manda el backend (etapas del scope y fechas del job).

const IDS = [
  "person.cache_lookup",
  "person.press_search",
  "person.context_analysis",
  "person.report_finalize",
  "person.persist",
] as const;

function stages(...statuses: DossierProgressStatus[]): DossierStageProgressEntry[] {
  return statuses.map((status, i) => ({
    stage_id: IDS[i],
    status,
    reason_code: null,
    revision: i,
    timestamp: null,
  }));
}

describe("summarizeStages", () => {
  it("la etapa en curso da el paso actual y las resueltas el avance", () => {
    const s = summarizeStages(stages("skipped", "completed", "running", "pending", "pending"));
    expect(s).toMatchObject({ total: 5, resolved: 2, current: 3, started: true, finished: false });
    expect(s.currentStage?.stage_id).toBe("person.context_analysis");
  });

  it("entre dos etapas, el paso actual es la siguiente pendiente", () => {
    const s = summarizeStages(stages("completed", "completed", "pending", "pending", "pending"));
    expect(s.current).toBe(3);
    expect(s.currentStage?.stage_id).toBe("person.context_analysis");
  });

  it("sin nada empezado no hay paso actual", () => {
    const s = summarizeStages(stages("pending", "pending", "pending", "pending", "pending"));
    expect(s).toMatchObject({ started: false, finished: false, current: null, resolved: 0 });
  });

  it("con todo resuelto (aunque algo falle) está terminado", () => {
    const s = summarizeStages(stages("skipped", "completed", "failed", "skipped", "failed"));
    expect(s).toMatchObject({ finished: true, current: null, resolved: 5 });
  });
});

describe("tiempo transcurrido", () => {
  it("formatea minutos y segundos, y horas si pasa de una", () => {
    expect(formatElapsed(0)).toBe("0:00");
    expect(formatElapsed(75)).toBe("1:15");
    expect(formatElapsed(3725)).toBe("1:02:05");
  });

  it("mide desde el inicio hasta el fin o hasta ahora", () => {
    const now = Date.parse("2026-11-30T12:01:00Z");
    expect(elapsedSeconds("2026-11-30T12:00:00Z", null, now)).toBe(60);
    expect(elapsedSeconds("2026-11-30T12:00:00Z", "2026-11-30T12:00:42Z", now)).toBe(42);
  });

  it("sin fecha válida no inventa un tiempo; un reloj adelantado no da negativos", () => {
    expect(elapsedSeconds(null, null, 0)).toBeNull();
    expect(elapsedSeconds("no es fecha", null, 0)).toBeNull();
    expect(elapsedSeconds("2026-11-30T12:00:10Z", null, Date.parse("2026-11-30T12:00:00Z"))).toBe(0);
  });
});
