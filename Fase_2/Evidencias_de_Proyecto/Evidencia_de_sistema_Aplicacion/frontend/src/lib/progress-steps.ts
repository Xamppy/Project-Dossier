/**
 * Resumen del avance de una persona (CHORE-2026-11-30-02): «paso X de N» y el
 * tiempo transcurrido, calculados solo con lo que ya manda el backend (las
 * etapas del scope y las fechas del job). No estima cuánto falta: el servidor
 * no lo dice y un porcentaje inventado engañaría.
 */
import { useEffect, useState } from "react";
import type { DossierStageProgressEntry } from "@/lib/dossier-api";

export type StageSummary = {
  total: number;
  /** Etapas que ya no van a cambiar: listas, omitidas, fallidas o canceladas. */
  resolved: number;
  /** Posición (desde 1) de la etapa en curso o de la siguiente pendiente. */
  current: number | null;
  currentStage: DossierStageProgressEntry | null;
  started: boolean;
  finished: boolean;
};

export function summarizeStages(stages: DossierStageProgressEntry[]): StageSummary {
  const total = stages.length;
  const resolved = stages.filter((s) => s.status !== "pending" && s.status !== "running").length;
  const started = stages.some((s) => s.status !== "pending");
  const finished = total > 0 && resolved === total;
  let index = stages.findIndex((s) => s.status === "running");
  // Entre dos etapas (o tras un evento perdido) el paso actual es la siguiente pendiente.
  if (index < 0 && started && !finished) index = stages.findIndex((s) => s.status === "pending");
  return {
    total,
    resolved,
    current: index >= 0 ? index + 1 : null,
    currentStage: index >= 0 ? stages[index] : null,
    started,
    finished,
  };
}

/** `m:ss`, o `h:mm:ss` desde la primera hora. */
export function formatElapsed(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(s / 3600);
  const minutes = Math.floor((s % 3600) / 60);
  const seconds = String(s % 60).padStart(2, "0");
  return hours > 0 ? `${hours}:${String(minutes).padStart(2, "0")}:${seconds}` : `${minutes}:${seconds}`;
}

/** Segundos entre el inicio y el fin (o `now`); `null` si no hay un inicio válido. */
export function elapsedSeconds(startIso: string | null | undefined, endIso: string | null | undefined, now: number): number | null {
  const start = startIso ? Date.parse(startIso) : Number.NaN;
  if (Number.isNaN(start)) return null;
  const endParsed = endIso ? Date.parse(endIso) : Number.NaN;
  const end = Number.isNaN(endParsed) ? now : endParsed;
  return Math.max(0, Math.floor((end - start) / 1000));
}

/** Tiempo transcurrido que se actualiza cada segundo mientras no haya fin. */
export function useElapsedSeconds(startIso: string | null | undefined, endIso: string | null | undefined): number | null {
  const [now, setNow] = useState(() => Date.now());
  const ticking = Boolean(startIso) && !endIso;
  useEffect(() => {
    if (!ticking) return;
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, [ticking, startIso]);
  return elapsedSeconds(startIso, endIso, now);
}
