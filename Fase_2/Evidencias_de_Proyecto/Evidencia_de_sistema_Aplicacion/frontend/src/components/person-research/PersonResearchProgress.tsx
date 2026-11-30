"use client";

/**
 * Etapas de la investigación de una persona (S5.4), tal como las declara el
 * servidor en el catálogo del scope: no hay una lista fija del cliente. Sirve
 * para Personas y para cada asistente de una reunión de Calendario.
 *
 * La modalidad sale del scope (`research_source`), nunca del formulario. En Web
 * pública el trabajo es una llamada a la IA sin buscador: se dice así y no se
 * muestran búsquedas, páginas ni fuentes que no ocurren.
 *
 * CHORE-2026-11-30-02: un resumen «paso X de N» con barra y tiempo transcurrido,
 * la etapa activa destacada con lo que está pasando, y una frase que explica los
 * estados que no se entienden solos («Sin coincidencias», «Omitido»).
 */
import type { DossierPersonProgressScope, DossierStageProgressEntry } from "@/lib/dossier-api";
import { formatElapsed, summarizeStages, useElapsedSeconds } from "@/lib/progress-steps";
import { useTranslation } from "@/providers/PreferencesProvider";
import {
  ProgressGlyph,
  entryTone,
  stageExplanation,
  stageHint,
  stageLabel,
  stageStatusText,
  toneColor,
  type ProgressTone,
} from "@/components/dossier/progress-display";

type TimeProps = {
  /** Inicio del job (`started_at` o, si falta, `created_at`). Sin él no se muestra tiempo. */
  startedAt?: string | null;
  /** Fin del job; con él se muestra la duración en vez del tiempo que corre. */
  finishedAt?: string | null;
};

type Props = TimeProps & {
  scope: DossierPersonProgressScope;
  variant?: "full" | "compact";
  /** `false` cuando otra tarjeta ya muestra el resumen (la de «Generando» en Personas). */
  showSummary?: boolean;
};

/** Etapa que resume a la persona en una línea: la que corre o, si no, el guardado. */
function summaryStage(scope: DossierPersonProgressScope): DossierStageProgressEntry | undefined {
  return (
    scope.stages.find((s) => s.status === "running") ??
    scope.stages.find((s) => s.stage_id === "person.persist") ??
    scope.stages.at(-1)
  );
}

/**
 * «Paso X de N: etapa», barra por etapas resueltas y tiempo. La barra no es un
 * porcentaje del trabajo: cuenta etapas, y la actual late hasta resolverse.
 */
export function PersonProgressSummary({ scope, startedAt, finishedAt }: TimeProps & { scope: DossierPersonProgressScope }) {
  const { t } = useTranslation();
  const summary = summarizeStages(scope.stages);
  const elapsed = useElapsedSeconds(startedAt, finishedAt);
  const stepText =
    summary.currentStage && summary.current
      ? t("progress.current_step", {
          current: summary.current,
          total: summary.total,
          stage: stageLabel(t, summary.currentStage.stage_id, scope.research_source),
        })
      : null;
  const share = (n: number) => (summary.total > 0 ? `${(n / summary.total) * 100}%` : "0%");

  return (
    <div data-progress-summary>
      {stepText ? (
        <p className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
          {stepText}
        </p>
      ) : !summary.started ? (
        <p className="text-xs" style={{ color: "var(--text-muted)" }}>
          {t("progress.waiting")}
        </p>
      ) : null}
      <div
        role="progressbar"
        aria-label={t("progress.bar_aria")}
        aria-valuemin={0}
        aria-valuemax={summary.total}
        aria-valuenow={summary.resolved}
        aria-valuetext={stepText ?? undefined}
        className="mt-2 flex h-1.5 w-full overflow-hidden rounded-full"
        style={{ backgroundColor: "var(--border-default)" }}
      >
        <div
          className="h-full transition-[width] duration-500"
          style={{ width: share(summary.resolved), backgroundColor: "var(--accent-from)" }}
        />
        {summary.currentStage ? (
          <div
            className="h-full motion-safe:animate-pulse"
            style={{ width: share(1), backgroundColor: "var(--accent-from)", opacity: 0.45 }}
          />
        ) : null}
      </div>
      {elapsed !== null ? (
        <p className="mt-1.5 text-xs tabular-nums" style={{ color: "var(--text-muted)" }}>
          {finishedAt
            ? t("progress.duration", { time: formatElapsed(elapsed) })
            : t("progress.elapsed", { time: formatElapsed(elapsed) })}
        </p>
      ) : null}
    </div>
  );
}

const LABEL_COLOR: Record<ProgressTone, string> = {
  running: "var(--text-primary)",
  success: "var(--text-secondary)",
  warning: "var(--text-primary)",
  error: "var(--text-primary)",
  pending: "var(--text-subtle)",
  muted: "var(--text-muted)",
};

function StageRow({ stage, source }: { stage: DossierStageProgressEntry; source: DossierPersonProgressScope["research_source"] }) {
  const { t } = useTranslation();
  const tone = entryTone(stage);
  const active = stage.status === "running";
  const explanation = active ? null : stageExplanation(t, stage);
  return (
    <li
      data-status={stage.status}
      data-tone={tone}
      data-active={active ? "true" : undefined}
      aria-current={active ? "step" : undefined}
      className={`flex gap-2.5 rounded-md px-2 ${active ? "border-l-2 py-2" : "py-1"}`}
      style={
        active
          ? { backgroundColor: "var(--alert-info-bg)", borderColor: "var(--accent-from)" }
          : undefined
      }
    >
      <span className="pt-px">
        <ProgressGlyph tone={tone} />
      </span>
      <div className="min-w-0 flex-1">
        <p className="flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
          <span
            data-stage-label
            className={active ? "text-sm font-semibold" : "text-xs font-medium"}
            style={{ color: LABEL_COLOR[tone] }}
          >
            {stageLabel(t, stage.stage_id, source)}
          </span>
          <span
            data-stage-status
            className={active ? "rounded-full px-1.5 text-[11px] font-medium" : "text-xs"}
            style={
              active
                ? { color: "var(--accent-from)", border: "1px solid var(--accent-from)" }
                : { color: tone === "success" ? "var(--status-success)" : toneColor(tone) }
            }
          >
            {stageStatusText(t, stage)}
          </span>
        </p>
        {active ? (
          <p data-stage-hint className="mt-0.5 text-xs" style={{ color: "var(--text-secondary)" }}>
            {stageHint(t, stage.stage_id, source)}
          </p>
        ) : null}
        {explanation ? (
          <p data-stage-explain className="mt-0.5 text-[11px] leading-snug" style={{ color: "var(--text-subtle)" }}>
            {explanation}
          </p>
        ) : null}
      </div>
    </li>
  );
}

export default function PersonResearchProgress({
  scope,
  variant = "full",
  startedAt,
  finishedAt,
  showSummary = true,
}: Props) {
  const { t } = useTranslation();
  const source = scope.research_source;
  const name = scope.label ?? t("dossier_jobs.person_label");
  const mode = t(source === "pdl" ? "person_research.source_pdl" : "person_research.source_gemini");

  if (variant === "compact") {
    // Sin ninguna etapa empezada (en Calendario las personas van después de la empresa),
    // la línea dice solo «Pendiente»: nombrar el guardado confundiría.
    const started = scope.stages.some((s) => s.status !== "pending");
    const stage = started ? summaryStage(scope) : undefined;
    const tone = stage ? entryTone(stage) : "pending";
    return (
      <p className="mt-1 flex flex-wrap items-baseline gap-x-1.5 text-xs" data-status={stage?.status}>
        <ProgressGlyph tone={tone} />
        <span className="font-medium" style={{ color: "var(--text-primary)" }}>
          {name}
        </span>
        <span style={{ color: toneColor(tone) }}>
          {stage
            ? `${stageLabel(t, stage.stage_id, source)} · ${stageStatusText(t, stage)}`
            : t("progress.status.pending")}
        </span>
      </p>
    );
  }

  return (
    <div>
      {showSummary ? (
        <div className="mb-3">
          <PersonProgressSummary scope={scope} startedAt={startedAt} finishedAt={finishedAt} />
        </div>
      ) : null}
      <p className="text-xs" style={{ color: "var(--text-muted)" }}>
        {t("progress.mode_label", { mode })}
        {source === "gemini_web" && !scope.live_web_search ? (
          <span className="block">{t("progress.no_live_web_search")}</span>
        ) : null}
      </p>
      {scope.origin === "redis_cache" ? (
        <p className="mt-1 text-xs" style={{ color: "var(--text-muted)" }}>
          {t("progress.from_cache")}
        </p>
      ) : null}
      <ol aria-label={t("progress.stages_aria", { name })} className="mt-2 space-y-0.5">
        {scope.stages.map((stage) => (
          <StageRow key={stage.stage_id} stage={stage} source={source} />
        ))}
      </ol>
    </div>
  );
}
