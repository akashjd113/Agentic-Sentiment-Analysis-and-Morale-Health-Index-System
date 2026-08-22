"use client";

import { useEffect, useMemo, useState } from "react";

import Sidebar from "./components/sidebar";
import StatCard from "./components/stat-card";

import {
  Activity,
  Brain,
  Smile,
  Clock3,
  Database,
  LayoutDashboard,
  Lightbulb,
  Loader2,
  MessageSquareText,
  RefreshCw,
  Search,
  Sparkles,
  TrendingUp,
  Users,
  X,
  Target,
  Heart,
} from "lucide-react";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";


// ============================================================
// TYPES
// ============================================================

type FeedbackRecord = {
  Feedback: string;
  Sentiment: string;
  Emotion: string;
  MHI_Score: number;
  Recommendation?: string;
  Executive_Summary?: string;
  Date: string;
};


type DashboardStats = {
  total_feedback: number;
  average_mhi: number;
  latest_mhi: number;
  positive_count: number;
  neutral_count: number;
  negative_count: number;
};


// ============================================================
// API
// ============================================================

const API_URL = "http://127.0.0.1:8000";


// ============================================================
// NAVIGATION
// ============================================================

const navigation = [
  {
    id: "dashboard",
    label: "Dashboard",
    icon: LayoutDashboard,
  },
  {
    id: "analyze",
    label: "Analyze Feedback",
    icon: MessageSquareText,
  },
  {
    id: "insights",
    label: "AI Insights",
    icon: Lightbulb,
  },
  {
    id: "recent",
    label: "Recent Feedback",
    icon: Clock3,
  },
];


// ============================================================
// MAIN
// ============================================================

export default function Home() {

  const [activePage, setActivePage] =
    useState("dashboard");

  const [feedback, setFeedback] =
    useState("");

  const [analysis, setAnalysis] =
    useState<FeedbackRecord | null>(null);

  const [feedbacks, setFeedbacks] =
    useState<FeedbackRecord[]>([]);

  const [stats, setStats] =
    useState<DashboardStats | null>(null);

  const [loading, setLoading] =
    useState(false);

  const [loadingData, setLoadingData] =
    useState(false);

  const [error, setError] =
    useState("");

  const [search, setSearch] =
    useState("");

  const [sidebarOpen, setSidebarOpen] =
    useState(false);


  // ==========================================================
  // FETCH DASHBOARD DATA
  // ==========================================================

  const fetchDashboardData = async () => {

    try {

      setLoadingData(true);

      const [
        statsResponse,
        feedbackResponse,
      ] = await Promise.all([

        fetch(
          `${API_URL}/dashboard/stats`
        ),

        fetch(
          `${API_URL}/feedback`
        ),

      ]);


      if (
        !statsResponse.ok ||
        !feedbackResponse.ok
      ) {

        throw new Error(
          "Failed to fetch dashboard data."
        );

      }


      const statsData =
        await statsResponse.json();

      const feedbackData =
        await feedbackResponse.json();


      setStats(statsData);

      setFeedbacks(
        feedbackData.data || []
      );


    } catch (error) {

      console.error(error);

      setError(
        "Unable to load dashboard data."
      );

    } finally {

      setLoadingData(false);

    }

  };


  // ==========================================================
  // INITIAL LOAD
  // ==========================================================

  useEffect(() => {

    fetchDashboardData();

  }, []);


  // ==========================================================
  // ANALYZE FEEDBACK
  // ==========================================================

  const analyzeFeedback = async () => {

    if (!feedback.trim()) {

      setError(
        "Please enter some employee feedback."
      );

      return;

    }


    setLoading(true);

    setError("");

    setAnalysis(null);


    try {

      const response = await fetch(
        `${API_URL}/analyze`,
        {
          method: "POST",

          headers: {
            "Content-Type":
              "application/json",
          },

          body: JSON.stringify({
            text: feedback,
          }),
        }
      );


      if (!response.ok) {

        const errorData =
          await response
            .json()
            .catch(() => null);

        throw new Error(
          errorData?.detail ||
          `API Error: ${response.status}`
        );

      }


      const data =
        await response.json();


      const result =
        data.result || {};


      setAnalysis({

        Feedback:
          result.Feedback ||
          feedback,

        Sentiment:
          result.Sentiment ||
          "Unknown",

        Emotion:
          result.Emotion ||
          "Unknown",

        MHI_Score:
          Number(
            result.MHI_Score ?? 0
          ),

        Recommendation:
          data.recommendation ||
          "",

        Executive_Summary:
          data.executive_summary ||
          "",

        Date:
          new Date().toISOString(),

      });


      setFeedback("");


      await fetchDashboardData();


    } catch (error: any) {

      console.error(error);

      setError(
        error?.message ||
        "Unable to connect to the AI backend."
      );

    } finally {

      setLoading(false);

    }

  };


  // ==========================================================
  // MHI CHART DATA
  // ==========================================================

  const mhiChartData = useMemo(() => {

    return [...feedbacks]
      .slice(-15)
      .map(
        (item, index) => ({

          index:
            index + 1,

          mhi:
            Number(
              item.MHI_Score
            ) || 0,

        })
      );

  }, [feedbacks]);


  // ==========================================================
  // SENTIMENT CHART
  // ==========================================================

  const sentimentChartData =
    useMemo(() => {

      return [

        {
          name: "Positive",
          value:
            stats?.positive_count ||
            0,
        },

        {
          name: "Neutral",
          value:
            stats?.neutral_count ||
            0,
        },

        {
          name: "Negative",
          value:
            stats?.negative_count ||
            0,
        },

      ];

    }, [stats]);


  // ==========================================================
  // RECENT FILTER
  // ==========================================================

  const filteredFeedbacks =
    useMemo(() => {

      const reversed =
        [...feedbacks]
          .reverse()
          .slice(0, 30);


      if (!search.trim()) {

        return reversed;

      }


      return reversed.filter(
        (item) =>

          item.Feedback
            ?.toLowerCase()
            .includes(
              search.toLowerCase()
            ) ||

          item.Sentiment
            ?.toLowerCase()
            .includes(
              search.toLowerCase()
            ) ||

          item.Emotion
            ?.toLowerCase()
            .includes(
              search.toLowerCase()
            )
      );

    }, [feedbacks, search]);


  // ==========================================================
  // MHI STATUS
  // ==========================================================

  const getMHIStatus = (
    score: number
  ) => {

    if (score >= 70) {

      return {
        label: "Healthy",
        className:
          "text-emerald-400",
      };

    }


    if (score >= 40) {

      return {
        label: "Moderate",
        className:
          "text-amber-400",
      };

    }


    return {
      label: "Critical",
      className:
        "text-red-400",
    };

  };


  // ==========================================================
  // RENDER
  // ==========================================================

  return (

    <div className="min-h-screen bg-[#070b14] text-white">


      {/* MOBILE OVERLAY */}

      {sidebarOpen && (

        <div
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
          onClick={() =>
            setSidebarOpen(false)
          }
        />

      )}


      {/* SIDEBAR */}

      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        sidebarOpen={sidebarOpen}
        setSidebarOpen={
          setSidebarOpen
        }
      />


      {/* MAIN */}

      <div className="lg:pl-72">


        {/* HEADER */}

        <header className="sticky top-0 z-30 border-b border-white/[0.06] bg-[#070b14]/90 backdrop-blur-xl">

          <div className="flex h-20 items-center justify-between px-5 lg:px-8">

            <div className="flex items-center gap-4">

              <button
                className="lg:hidden"
                onClick={() =>
                  setSidebarOpen(true)
                }
              >

                <LayoutDashboard />

              </button>


              <div>

                <p className="text-xs text-slate-500">
                  Morale Intelligence
                </p>

                <h2 className="text-lg font-semibold">
                  {
                    navigation.find(
                      (item) =>
                        item.id ===
                        activePage
                    )?.label
                  }
                </h2>

              </div>

            </div>


            <div className="flex items-center gap-3">

              <button
                onClick={
                  fetchDashboardData
                }
                className="rounded-xl border border-white/[0.07] p-2.5 text-slate-400 transition hover:bg-white/[0.04] hover:text-white"
              >

                <RefreshCw
                  size={17}
                  className={
                    loadingData
                      ? "animate-spin"
                      : ""
                  }
                />

              </button>


              <div className="hidden items-center gap-2 rounded-full border border-emerald-500/10 bg-emerald-500/[0.05] px-3 py-2 sm:flex">

                <span className="h-2 w-2 rounded-full bg-emerald-400" />

                <span className="text-xs text-emerald-400">
                  Operational
                </span>

              </div>

            </div>

          </div>

        </header>


        {/* CONTENT */}

        <main className="mx-auto max-w-[1500px] p-5 lg:p-8">


          {/* ERROR */}

          {error && (

            <div className="mb-6 flex items-center justify-between rounded-xl border border-red-500/20 bg-red-500/5 px-4 py-3 text-sm text-red-400">

              <span>
                {error}
              </span>

              <button
                onClick={() =>
                  setError("")
                }
              >

                <X size={16} />

              </button>

            </div>

          )}


          {/* DASHBOARD */}

          {activePage ===
            "dashboard" && (

            <DashboardPage

              stats={stats}

              feedbacks={
                feedbacks
              }

              mhiChartData={
                mhiChartData
              }

              sentimentChartData={
                sentimentChartData
              }

              getMHIStatus={
                getMHIStatus
              }

            />

          )}


          {/* ANALYZE */}

          {activePage ===
            "analyze" && (

            <AnalyzePage

              feedback={feedback}

              setFeedback={
                setFeedback
              }

              loading={loading}

              analysis={analysis}

              error={error}

              onAnalyze={
                analyzeFeedback
              }

            />

          )}


          {/* AI INSIGHTS */}

          {activePage ===
            "insights" && (

            <InsightsPage
              feedbacks={
                feedbacks
              }
            />

          )}


          {/* RECENT */}

          {activePage ===
            "recent" && (

            <RecentPage

              feedbacks={
                filteredFeedbacks
              }

              search={search}

              setSearch={
                setSearch
              }

            />

          )}

        </main>

      </div>

    </div>

  );

}


// ============================================================
// DASHBOARD PAGE
// ============================================================

function DashboardPage({
  stats,
  feedbacks,
  mhiChartData,
  sentimentChartData,
  getMHIStatus,
}: any) {

  const safeStats =
    stats ?? {

      latest_mhi: 0,
      average_mhi: 0,
      total_feedback: 0,
      positive_count: 0,
      neutral_count: 0,
      negative_count: 0,

    };


  const mhi =
    Number(
      safeStats.latest_mhi
    ) || 0;


  const status =
    getMHIStatus(mhi);


  return (

    <div className="space-y-8">


      {/* HERO */}

      <div>

        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
          Overview
        </p>

        <h1 className="text-3xl font-bold tracking-tight lg:text-4xl">
          Morale Intelligence
        </h1>

        <p className="mt-2 max-w-2xl text-sm text-slate-500">
          Monitor employee sentiment, emotional wellbeing and organizational morale in real time.
        </p>

      </div>


      {/* STAT CARDS */}

      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">

        <StatCard
          title="Current MHI"
          value={
            safeStats.latest_mhi
          }
          subtitle="Latest morale score"
          icon={
            <Activity className="h-5 w-5" />
          }
          iconClassName="bg-blue-500/10 text-blue-400"
          valueClassName="text-blue-400"
        />


        <StatCard
          title="Average MHI"
          value={
            safeStats.average_mhi
          }
          subtitle="Overall morale"
          icon={
            <TrendingUp className="h-5 w-5" />
          }
          iconClassName="bg-purple-500/10 text-purple-400"
          valueClassName="text-purple-400"
        />


        <StatCard
          title="Total Feedback"
          value={
            safeStats.total_feedback
          }
          subtitle="Feedback analyzed"
          icon={
            <MessageSquareText className="h-5 w-5" />
          }
          iconClassName="bg-cyan-500/10 text-cyan-400"
        />


        <StatCard
          title="Positive Feedback"
          value={
            safeStats.positive_count
          }
          subtitle="Positive sentiment"
          icon={
            <Smile className="h-5 w-5" />
          }
          iconClassName="bg-emerald-500/10 text-emerald-400"
          valueClassName="text-emerald-400"
        />

      </div>


      {/* CHART GRID */}

      <div className="grid gap-6 xl:grid-cols-[1.7fr_1fr]">


        {/* MHI TREND */}

        <div className="rounded-2xl border border-white/[0.06] bg-[#0b101b] p-6">

          <div className="mb-6 flex items-center justify-between">

            <div>

              <h3 className="font-semibold">
                Morale Trend
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Latest MHI measurements
              </p>

            </div>


            <div
              className={`rounded-full bg-white/[0.04] px-3 py-1 text-xs ${status.className}`}
            >
              {status.label}
            </div>

          </div>


          <div className="h-[300px]">

            {mhiChartData.length > 0 ? (

              <ResponsiveContainer
                width="100%"
                height="100%"
              >

                <AreaChart
                  data={
                    mhiChartData
                  }
                >

                  <defs>

                    <linearGradient
                      id="mhiGradient"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >

                      <stop
                        offset="0%"
                        stopColor="#3b82f6"
                        stopOpacity={0.3}
                      />

                      <stop
                        offset="100%"
                        stopColor="#3b82f6"
                        stopOpacity={0}
                      />

                    </linearGradient>

                  </defs>


                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#ffffff08"
                  />


                  <XAxis
                    dataKey="index"
                    stroke="#475569"
                    tickLine={false}
                    axisLine={false}
                  />


                  <YAxis
                    domain={[
                      0,
                      100,
                    ]}
                    stroke="#475569"
                    tickLine={false}
                    axisLine={false}
                  />


                  <Tooltip
                    contentStyle={{
                      background:
                        "#0f172a",
                      border:
                        "1px solid #ffffff12",
                      borderRadius:
                        "12px",
                      color: "#fff",
                    }}
                  />


                  <Area
                    type="monotone"
                    dataKey="mhi"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    fill="url(#mhiGradient)"
                  />

                </AreaChart>

              </ResponsiveContainer>

            ) : (

              <EmptyState
                icon={Activity}
                text="No MHI data available yet."
              />

            )}

          </div>

        </div>


        {/* SENTIMENT */}

        <div className="rounded-2xl border border-white/[0.06] bg-[#0b101b] p-6">

          <h3 className="font-semibold">
            Sentiment Distribution
          </h3>

          <p className="mt-1 text-xs text-slate-500">
            Overall employee sentiment
          </p>


          <div className="mt-5 h-[230px]">

            <ResponsiveContainer
              width="100%"
              height="100%"
            >

              <PieChart>

                <Pie
                  data={
                    sentimentChartData
                  }
                  dataKey="value"
                  nameKey="name"
                  innerRadius={65}
                  outerRadius={90}
                  paddingAngle={4}
                >

                  <Cell fill="#10b981" />

                  <Cell fill="#f59e0b" />

                  <Cell fill="#ef4444" />

                </Pie>


                <Tooltip
                  contentStyle={{
                    background:
                      "#0f172a",
                    border:
                      "1px solid #ffffff12",
                    borderRadius:
                      "12px",
                  }}
                />

              </PieChart>

            </ResponsiveContainer>

          </div>


          <div className="space-y-3">

            <LegendRow
              label="Positive"
              value={
                stats?.positive_count ||
                0
              }
              color="bg-emerald-400"
            />


            <LegendRow
              label="Neutral"
              value={
                stats?.neutral_count ||
                0
              }
              color="bg-amber-400"
            />


            <LegendRow
              label="Negative"
              value={
                stats?.negative_count ||
                0
              }
              color="bg-red-400"
            />

          </div>

        </div>

      </div>


      {/* RECENT */}

      <div className="rounded-2xl border border-white/[0.06] bg-[#0b101b]">

        <div className="flex items-center justify-between border-b border-white/[0.06] px-6 py-5">

          <div>

            <h3 className="font-semibold">
              Recent Activity
            </h3>

            <p className="mt-1 text-xs text-slate-500">
              Latest employee feedback
            </p>

          </div>

        </div>


        <div className="divide-y divide-white/[0.05]">

          {feedbacks
            .slice(-5)
            .reverse()
            .map(
              (
                item: FeedbackRecord,
                index: number
              ) => (

                <div
                  key={index}
                  className="flex items-center gap-4 px-6 py-4"
                >

                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-blue-500/10 text-blue-400">

                    <MessageSquareText
                      size={17}
                    />

                  </div>


                  <div className="min-w-0 flex-1">

                    <p className="truncate text-sm text-slate-300">
                      {item.Feedback}
                    </p>

                    <p className="mt-1 text-xs text-slate-600">
                      {item.Emotion}
                    </p>

                  </div>


                  <div className="text-right">

                    <p className="font-semibold text-blue-400">
                      {item.MHI_Score}
                    </p>

                    <p className="text-[10px] text-slate-600">
                      MHI
                    </p>

                  </div>

                </div>

              )
            )}

        </div>

      </div>

    </div>

  );

}


// ============================================================
// ANALYZE PAGE
// ============================================================

function AnalyzePage({
  feedback,
  setFeedback,
  loading,
  analysis,
  error,
  onAnalyze,
}: any) {

  return (

    <div className="mx-auto max-w-6xl space-y-8">


      <div>

        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
          AI Analysis
        </p>

        <h1 className="text-3xl font-bold">
          Analyze Employee Feedback
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Your ML models and AI agent will analyze the feedback and generate actionable insights.
        </p>

      </div>


      <div className="grid gap-6 lg:grid-cols-2">


        {/* INPUT */}

        <div className="rounded-2xl border border-white/[0.06] bg-[#0b101b] p-6">

          <div className="flex items-center gap-3">

            <div className="rounded-xl bg-blue-500/10 p-3 text-blue-400">

              <MessageSquareText />

            </div>


            <div>

              <h2 className="font-semibold">
                Feedback Input
              </h2>

              <p className="text-xs text-slate-500">
                Enter employee feedback
              </p>

            </div>

          </div>


          <textarea
            value={feedback}
            onChange={(e) =>
              setFeedback(
                e.target.value
              )
            }
            placeholder="Example: I really enjoy working with my team, but the workload has become difficult recently..."
            className="mt-6 min-h-[300px] w-full resize-none rounded-xl border border-white/[0.07] bg-[#070b14] p-4 text-sm leading-relaxed text-white outline-none placeholder:text-slate-700 focus:border-blue-500/50"
          />


          {error && (

            <p className="mt-3 text-sm text-red-400">
              {error}
            </p>

          )}


          <button
            onClick={onAnalyze}
            disabled={loading}
            className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 px-5 py-3.5 text-sm font-semibold shadow-lg shadow-blue-500/10 transition hover:opacity-90 disabled:opacity-50"
          >

            {loading ? (

              <>

                <Loader2
                  size={17}
                  className="animate-spin"
                />

                AI is analyzing...

              </>

            ) : (

              <>

                <Sparkles
                  size={17}
                />

                Analyze Feedback

              </>

            )}

          </button>

        </div>


        {/* RESULTS */}

        <div className="rounded-2xl border border-white/[0.06] bg-[#0b101b] p-6">

          <div className="mb-6">

            <h2 className="font-semibold">
              AI Analysis
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              Results from your ML + Agentic AI pipeline
            </p>

          </div>


          {!analysis &&
            !loading && (

              <EmptyState
                icon={Brain}
                text="Submit feedback to generate AI analysis."
              />

            )}


          {loading && (

            <div className="flex min-h-[400px] flex-col items-center justify-center">

              <div className="rounded-2xl bg-blue-500/10 p-5 text-blue-400">

                <Brain
                  size={40}
                  className="animate-pulse"
                />

              </div>


              <p className="mt-5 font-medium">
                AI is analyzing...
              </p>


              <p className="mt-2 text-xs text-slate-600">
                Running sentiment, emotion and MHI models
              </p>

            </div>

          )}


          {analysis && (

            <div className="space-y-4">


              {/* MHI */}

              <div className="rounded-2xl border border-blue-500/10 bg-gradient-to-br from-blue-500/10 to-violet-500/5 p-6">

                <p className="text-xs uppercase tracking-wider text-slate-500">
                  Morale Health Index
                </p>


                <div className="mt-2 flex items-end gap-2">

                  <span className="text-6xl font-bold tracking-tight text-blue-400">
                    {analysis.MHI_Score}
                  </span>

                  <span className="mb-2 text-sm text-slate-600">
                    / 100
                  </span>

                </div>

              </div>


              {/* SENTIMENT */}

              <ResultRow
                label="Sentiment"
                value={
                  analysis.Sentiment
                }
              />


              {/* EMOTION */}

              <ResultRow
                label="Emotion"
                value={
                  analysis.Emotion
                }
              />


              {/* SUMMARY */}

              {analysis.Executive_Summary && (

                <div className="rounded-xl border border-white/[0.06] bg-[#070b14] p-4">

                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Executive Summary
                  </p>

                  <p className="mt-3 text-sm leading-relaxed text-slate-400">
                    {cleanAIText(
                      analysis.Executive_Summary
                    )}
                  </p>

                </div>

              )}


              {/* RECOMMENDATION */}

              {analysis.Recommendation && (

                <div className="rounded-xl border border-violet-500/10 bg-violet-500/5 p-4">

                  <div className="flex gap-3">

                    <Lightbulb
                      size={18}
                      className="mt-0.5 shrink-0 text-violet-400"
                    />

                    <div>

                      <p className="text-xs font-semibold uppercase tracking-wider text-violet-400">
                        AI Recommendation
                      </p>

                      <p className="mt-2 text-sm leading-relaxed text-slate-400">
                        {cleanAIText(
                          analysis.Recommendation
                        )}
                      </p>

                    </div>

                  </div>

                </div>

              )}

            </div>

          )}

        </div>

      </div>

    </div>

  );

}


// ============================================================
// PREMIUM AI INSIGHTS PAGE
// ============================================================

function InsightsPage({
  feedbacks,
}: {
  feedbacks: FeedbackRecord[];
}) {


  // ----------------------------------------------------------
  // Get latest AI-generated insight
  // ----------------------------------------------------------

  const latestInsight =
    [...feedbacks]
      .reverse()
      .find(
        (item) =>
          item.Recommendation ||
          item.Executive_Summary
      );


  // ----------------------------------------------------------
  // Empty state
  // ----------------------------------------------------------

  if (!latestInsight) {

    return (

      <div className="space-y-8">


        <div>

          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">
            Agentic Intelligence
          </p>

          <h1 className="text-3xl font-bold tracking-tight lg:text-4xl">
            AI Insights
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            AI-generated executive insights and actionable recommendations.
          </p>

        </div>


        <div className="overflow-hidden rounded-3xl border border-violet-500/10 bg-[#0b101b]">

          <EmptyState
            icon={Lightbulb}
            text="AI recommendations will appear here after feedback is analyzed."
          />

        </div>

      </div>

    );

  }


  const mhi =
    Number(
      latestInsight.MHI_Score
    ) || 0;


  const sentiment =
    latestInsight.Sentiment ||
    "Unknown";


  const emotion =
    latestInsight.Emotion ||
    "Unknown";


  const recommendation =
    cleanAIText(
      latestInsight.Recommendation ||
      "No recommendation available."
    );


  const executiveSummary =
    cleanAIText(
      latestInsight.Executive_Summary ||
      "No executive summary available."
    );


  // ----------------------------------------------------------
  // Sentiment style
  // ----------------------------------------------------------

  const sentimentInfo =
    getSentimentStyle(
      sentiment
    );


  return (

    <div className="space-y-7">


      {/* =====================================================
          PREMIUM HEADER
      ===================================================== */}

      <div className="relative overflow-hidden rounded-3xl border border-violet-500/15 bg-gradient-to-br from-[#101025] via-[#0b101b] to-[#070b14] p-6 shadow-[0_0_60px_rgba(139,92,246,0.05)] lg:p-8">


        {/* Background glow */}

        <div className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-violet-600/10 blur-3xl" />

        <div className="pointer-events-none absolute -bottom-32 left-1/3 h-64 w-64 rounded-full bg-blue-600/10 blur-3xl" />


        <div className="relative flex flex-col justify-between gap-6 lg:flex-row lg:items-center">


          {/* TITLE */}

          <div className="flex items-center gap-4">

            <div className="relative flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl border border-violet-400/20 bg-gradient-to-br from-violet-500/20 to-blue-500/10 text-violet-300 shadow-[0_0_30px_rgba(139,92,246,0.15)]">

              <Sparkles
                size={30}
              />

              <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-violet-300 shadow-[0_0_10px_rgba(167,139,250,0.9)]" />

            </div>


            <div>

              <p className="text-xs font-bold uppercase tracking-[0.24em] text-violet-400">
                Agentic Intelligence
              </p>

              <h1 className="mt-1 text-2xl font-bold tracking-tight text-white lg:text-3xl">
                Latest AI Insight
              </h1>

              <p className="mt-1 text-xs text-slate-500">
                Generated from the latest employee feedback
              </p>

            </div>

          </div>


          {/* BADGES */}

          <div className="flex flex-wrap items-center gap-3">


            {/* MHI */}

            <div className="flex items-center gap-2 rounded-full border border-blue-500/20 bg-blue-500/[0.08] px-4 py-2.5 shadow-[0_0_25px_rgba(59,130,246,0.08)]">

              <Activity
                size={16}
                className="text-blue-400"
              />

              <span className="text-xs text-slate-400">
                MHI
              </span>

              <span className="font-bold text-blue-400">
                {mhi}
              </span>

            </div>


            {/* SENTIMENT */}

            <div className="flex items-center gap-2 rounded-full border border-white/[0.07] bg-white/[0.03] px-4 py-2.5">

              <span className="text-xs text-slate-400">
                {sentiment
                  .replace(
                    /[🟢🟡🔴]/g,
                    ""
                  )
                  .trim()}
              </span>

              <span
                className={`h-2.5 w-2.5 rounded-full ${sentimentInfo.dot}`}
              />

            </div>

          </div>

        </div>

      </div>


      {/* =====================================================
          EXECUTIVE SUMMARY
      ===================================================== */}

      <div className="group relative overflow-hidden rounded-3xl border border-blue-500/15 bg-gradient-to-br from-[#0b1425] via-[#0a101c] to-[#070b14] p-6 shadow-[0_0_50px_rgba(37,99,235,0.04)] lg:p-8">


        {/* Decorative glow */}

        <div className="pointer-events-none absolute -right-20 top-0 h-72 w-72 rounded-full bg-blue-500/[0.06] blur-3xl transition duration-700 group-hover:bg-blue-500/[0.10]" />

        <div className="pointer-events-none absolute right-10 top-10 h-32 w-32 rounded-full border border-blue-500/[0.05]" />

        <div className="pointer-events-none absolute right-16 top-16 h-20 w-20 rounded-full border border-blue-500/[0.05]" />


        <div className="relative">


          {/* SECTION HEADER */}

          <div className="flex items-center gap-3">

            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-blue-500/20 bg-blue-500/10 text-blue-400">

              <Brain
                size={21}
              />

            </div>


            <div>

              <p className="text-xs font-bold uppercase tracking-[0.18em] text-blue-400">
                Executive Summary
              </p>

              <p className="mt-0.5 text-[11px] text-slate-600">
                AI interpretation of employee sentiment
              </p>

            </div>

          </div>


          {/* SUMMARY CONTENT */}

          <div className="mt-7 max-w-4xl">

            <div className="border-l-2 border-blue-500/40 pl-5">

              <p className="text-[15px] leading-8 text-slate-300 lg:text-base">
                {executiveSummary}
              </p>

            </div>

          </div>


          {/* INSIGHT METADATA */}

          <div className="mt-7 flex flex-wrap gap-3">

            <InsightMeta
              label="Emotion"
              value={emotion}
              icon={
                <Heart size={14} />
              }
            />

            <InsightMeta
              label="MHI"
              value={`${mhi}/100`}
              icon={
                <Activity
                  size={14}
                />
              }
            />

            <InsightMeta
              label="Analysis"
              value="AI + ML"
              icon={
                <Sparkles
                  size={14}
                />
              }
            />

          </div>

        </div>

      </div>


      {/* =====================================================
          PREMIUM RECOMMENDATION
      ===================================================== */}

      <div className="group relative overflow-hidden rounded-3xl border border-violet-500/25 bg-gradient-to-br from-[#15112c] via-[#0f0d24] to-[#0a0b17] p-6 shadow-[0_0_70px_rgba(139,92,246,0.08)] transition duration-500 hover:border-violet-400/30 lg:p-8">


        {/* ===================================================
            GLOW BACKGROUND
        =================================================== */}

        <div className="pointer-events-none absolute -right-24 -top-24 h-80 w-80 rounded-full bg-violet-600/10 blur-3xl transition duration-700 group-hover:bg-violet-600/15" />

        <div className="pointer-events-none absolute -bottom-32 left-1/3 h-80 w-80 rounded-full bg-fuchsia-600/[0.06] blur-3xl" />


        {/* ===================================================
            TOP CONTENT
        =================================================== */}

        <div className="relative grid gap-8 lg:grid-cols-[1fr_240px]">


          {/* LEFT */}

          <div>


            {/* LABEL */}

            <div className="flex flex-wrap items-center gap-3">

              <div className="flex items-center gap-3">

                <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-500/10 text-violet-300 shadow-[0_0_25px_rgba(139,92,246,0.12)]">

                  <Lightbulb
                    size={22}
                  />

                </div>


                <div>

                  <p className="text-sm font-bold uppercase tracking-[0.14em] text-violet-300">
                    AI Recommendation
                  </p>

                  <p className="mt-0.5 text-[11px] text-slate-600">
                    Agent-generated action plan
                  </p>

                </div>

              </div>


              <span className="rounded-full border border-violet-400/20 bg-violet-500/10 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-wider text-violet-300">
                Action Focused
              </span>

            </div>


            {/* MAIN RECOMMENDATION */}

            <div className="mt-7 max-w-3xl">

              <p className="text-xl font-semibold leading-8 text-white lg:text-2xl lg:leading-9">
                {recommendation}
              </p>

            </div>


            {/* SUPPORTING TEXT */}

            <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-500">
              The recommendation is generated by the agentic analysis pipeline using the employee's sentiment, detected emotion and Morale Health Index.
            </p>

          </div>


          {/* =================================================
              TARGET VISUAL
          ================================================= */}

          <div className="relative hidden min-h-[190px] items-center justify-center lg:flex">


            {/* Outer glow */}

            <div className="absolute h-44 w-44 rounded-full bg-violet-500/10 blur-2xl" />


            {/* Rings */}

            <div className="absolute h-40 w-40 rounded-full border border-violet-400/10" />

            <div className="absolute h-32 w-32 rounded-full border border-violet-400/15" />

            <div className="absolute h-24 w-24 rounded-full border border-fuchsia-400/20" />


            {/* Target */}

            <div className="relative flex h-24 w-24 items-center justify-center rounded-full border border-violet-300/40 bg-gradient-to-br from-violet-500/30 to-fuchsia-500/10 shadow-[0_0_45px_rgba(168,85,247,0.3)]">

              <div className="absolute h-16 w-16 rounded-full border border-fuchsia-300/50" />

              <div className="absolute h-9 w-9 rounded-full border border-pink-300/60" />

              <Target
                size={31}
                className="relative text-fuchsia-300 drop-shadow-[0_0_10px_rgba(244,114,182,0.7)]"
              />

            </div>


            {/* Floating spark */}

            <Sparkles
              size={18}
              className="absolute right-5 top-7 text-violet-300"
            />

          </div>

        </div>


        {/* ===================================================
            ACTION CARDS
        =================================================== */}

        <div className="relative mt-8 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">


          <RecommendationAction
            icon={
              <Users
                size={20}
              />
            }
            title="Recognize Efforts"
            description="Acknowledge employee contributions"
          />


          <RecommendationAction
            icon={
              <MessageSquareText
                size={20}
              />
            }
            title="Maintain Support"
            description="Keep communication open and positive"
          />


          <RecommendationAction
            icon={
              <Heart
                size={20}
              />
            }
            title="Encourage Balance"
            description="Promote work-life wellbeing"
          />


          <RecommendationAction
            icon={
              <TrendingUp
                size={20}
              />
            }
            title="Sustain Momentum"
            description="Build on current morale strength"
          />

        </div>


        {/* ===================================================
            FOOTER
        =================================================== */}

        <div className="relative mt-6 flex flex-col justify-between gap-3 border-t border-white/[0.05] pt-5 sm:flex-row sm:items-center">

          <div className="flex items-center gap-2">

            <span className="h-1.5 w-1.5 rounded-full bg-violet-400 shadow-[0_0_8px_rgba(167,139,250,0.8)]" />

            <span className="text-[11px] text-slate-600">
              AI-generated recommendation
            </span>

          </div>


          <span className="text-[11px] text-slate-700">
            {new Date(
              latestInsight.Date
            ).toLocaleString()}
          </span>

        </div>

      </div>


      {/* =====================================================
          PREVIOUS AI INSIGHTS
      ===================================================== */}

      <PreviousInsights
        feedbacks={feedbacks}
        latestDate={
          latestInsight.Date
        }
      />

    </div>

  );

}


// ============================================================
// PREVIOUS INSIGHTS
// ============================================================

function PreviousInsights({
  feedbacks,
  latestDate,
}: {
  feedbacks: FeedbackRecord[];
  latestDate: string;
}) {

  const previous =
    [...feedbacks]
      .reverse()
      .filter(
        (item) =>
          item.Recommendation &&
          item.Date !== latestDate
      )
      .slice(0, 6);


  if (
    previous.length === 0
  ) {

    return null;

  }


  return (

    <div className="space-y-5 pt-2">


      <div>

        <p className="text-xs font-bold uppercase tracking-[0.18em] text-slate-600">
          Insight History
        </p>

        <h2 className="mt-1 text-lg font-semibold">
          Previous AI Recommendations
        </h2>

      </div>


      <div className="grid gap-4 lg:grid-cols-2">

        {previous.map(
          (
            item,
            index
          ) => (

            <div
              key={index}
              className="rounded-2xl border border-white/[0.06] bg-[#0b101b] p-5 transition hover:border-violet-500/20 hover:bg-[#0d111d]"
            >

              <div className="flex items-start gap-4">

                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-violet-400">

                  <Lightbulb
                    size={18}
                  />

                </div>


                <div className="min-w-0 flex-1">

                  <div className="flex flex-wrap items-center justify-between gap-2">

                    <span className="text-[11px] text-slate-600">
                      {new Date(
                        item.Date
                      ).toLocaleString()}
                    </span>


                    <span className="rounded-full bg-blue-500/10 px-2.5 py-1 text-[10px] font-semibold text-blue-400">
                      MHI{" "}
                      {
                        item.MHI_Score
                      }
                    </span>

                  </div>


                  <p className="mt-3 text-sm leading-6 text-slate-400">
                    {cleanAIText(
                      item.Recommendation ||
                      ""
                    )}
                  </p>


                  <div className="mt-4 flex flex-wrap gap-2">

                    <span className="rounded-lg bg-white/[0.03] px-2.5 py-1 text-[10px] text-slate-600">
                      {item.Sentiment}
                    </span>

                    <span className="rounded-lg bg-white/[0.03] px-2.5 py-1 text-[10px] text-slate-600">
                      {item.Emotion}
                    </span>

                  </div>

                </div>

              </div>

            </div>

          )
        )}

      </div>

    </div>

  );

}


// ============================================================
// RECOMMENDATION ACTION
// ============================================================

function RecommendationAction({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {

  return (

    <div className="group/action rounded-2xl border border-violet-400/[0.08] bg-[#0c0b1d]/80 p-4 transition duration-300 hover:-translate-y-0.5 hover:border-violet-400/20 hover:bg-violet-500/[0.06]">

      <div className="flex items-start gap-3">

        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-violet-400/10 bg-violet-500/[0.07] text-violet-300 transition group-hover/action:border-violet-400/20 group-hover/action:bg-violet-500/10">

          {icon}

        </div>


        <div className="min-w-0">

          <p className="text-sm font-semibold text-violet-200">
            {title}
          </p>

          <p className="mt-1 text-xs leading-5 text-slate-600">
            {description}
          </p>

        </div>

      </div>

    </div>

  );

}


// ============================================================
// INSIGHT META
// ============================================================

function InsightMeta({
  label,
  value,
  icon,
}: {
  label: string;
  value: string;
  icon: React.ReactNode;
}) {

  return (

    <div className="flex items-center gap-2 rounded-xl border border-white/[0.05] bg-white/[0.02] px-3 py-2">

      <span className="text-slate-600">
        {icon}
      </span>

      <span className="text-[10px] uppercase tracking-wider text-slate-700">
        {label}
      </span>

      <span className="text-xs font-medium text-slate-400">
        {value}
      </span>

    </div>

  );

}


// ============================================================
// SENTIMENT STYLE
// ============================================================

function getSentimentStyle(
  sentiment: string
) {

  const value =
    sentiment.toLowerCase();


  if (
    value.includes("positive")
  ) {

    return {
      dot: "bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)]",
    };

  }


  if (
    value.includes("negative")
  ) {

    return {
      dot: "bg-red-400 shadow-[0_0_8px_rgba(248,113,113,0.8)]",
    };

  }


  return {
    dot: "bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.8)]",
  };

}


// ============================================================
// CLEAN AI TEXT
// ============================================================

function cleanAIText(
  text: string
) {

  return text
    .replace(
      /\*\*/g,
      ""
    )
    .replace(
      /^#+\s*/gm,
      ""
    )
    .replace(
      /^[-•]\s*/gm,
      ""
    )
    .trim();

}


// ============================================================
// RECENT PAGE
// ============================================================

function RecentPage({
  feedbacks,
  search,
  setSearch,
}: any) {

  return (

    <div className="space-y-8">


      <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">

        <div>

          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-cyan-400">
            Feedback Archive
          </p>

          <h1 className="text-3xl font-bold">
            Recent Feedback
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Latest 30 employee feedback records.
          </p>

        </div>


        <div className="relative w-full lg:w-80">

          <Search
            size={17}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-600"
          />


          <input
            value={search}
            onChange={(e) =>
              setSearch(
                e.target.value
              )
            }
            placeholder="Search feedback..."
            className="w-full rounded-xl border border-white/[0.07] bg-[#0b101b] py-3 pl-10 pr-4 text-sm outline-none placeholder:text-slate-700 focus:border-blue-500/30"
          />

        </div>

      </div>


      <div className="overflow-hidden rounded-2xl border border-white/[0.06] bg-[#0b101b]">

        <div className="overflow-x-auto">

          <table className="w-full min-w-[850px]">

            <thead>

              <tr className="border-b border-white/[0.06] text-left">

                <th className="px-6 py-4 text-xs font-medium uppercase tracking-wider text-slate-600">
                  Feedback
                </th>

                <th className="px-6 py-4 text-xs font-medium uppercase tracking-wider text-slate-600">
                  Sentiment
                </th>

                <th className="px-6 py-4 text-xs font-medium uppercase tracking-wider text-slate-600">
                  Emotion
                </th>

                <th className="px-6 py-4 text-xs font-medium uppercase tracking-wider text-slate-600">
                  MHI
                </th>

                <th className="px-6 py-4 text-xs font-medium uppercase tracking-wider text-slate-600">
                  Date
                </th>

              </tr>

            </thead>


            <tbody className="divide-y divide-white/[0.05]">

              {feedbacks.map(
                (
                  item: FeedbackRecord,
                  index: number
                ) => (

                  <tr
                    key={index}
                    className="transition hover:bg-white/[0.02]"
                  >

                    <td className="max-w-[400px] px-6 py-5">

                      <p className="truncate text-sm text-slate-300">
                        {item.Feedback}
                      </p>

                    </td>


                    <td className="px-6 py-5">

                      <span className="whitespace-nowrap rounded-full bg-white/[0.04] px-3 py-1.5 text-xs">
                        {item.Sentiment}
                      </span>

                    </td>


                    <td className="px-6 py-5">

                      <span className="text-sm text-slate-400">
                        {item.Emotion}
                      </span>

                    </td>


                    <td className="px-6 py-5">

                      <span className="font-semibold text-blue-400">
                        {item.MHI_Score}
                      </span>

                    </td>


                    <td className="whitespace-nowrap px-6 py-5 text-xs text-slate-600">

                      {new Date(
                        item.Date
                      ).toLocaleString()}

                    </td>

                  </tr>

                )
              )}

            </tbody>

          </table>

        </div>


        {feedbacks.length === 0 && (

          <EmptyState
            icon={Database}
            text="No feedback records found."
          />

        )}

      </div>

    </div>

  );

}


// ============================================================
// RESULT ROW
// ============================================================

function ResultRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {

  return (

    <div className="flex items-center justify-between rounded-xl border border-white/[0.06] bg-[#070b14] p-4">

      <span className="text-sm text-slate-500">
        {label}
      </span>

      <span className="font-semibold text-white">
        {value}
      </span>

    </div>

  );

}


// ============================================================
// LEGEND
// ============================================================

function LegendRow({
  label,
  value,
  color,
}: any) {

  return (

    <div className="flex items-center justify-between">

      <div className="flex items-center gap-2">

        <span
          className={`h-2 w-2 rounded-full ${color}`}
        />

        <span className="text-xs text-slate-500">
          {label}
        </span>

      </div>


      <span className="text-xs font-semibold text-slate-300">
        {value}
      </span>

    </div>

  );

}


// ============================================================
// EMPTY STATE
// ============================================================

function EmptyState({
  icon: Icon,
  text,
}: any) {

  return (

    <div className="flex min-h-[250px] flex-col items-center justify-center text-center">

      <div className="rounded-2xl border border-white/[0.06] bg-white/[0.02] p-5 text-slate-700">

        <Icon size={30} />

      </div>


      <p className="mt-4 max-w-sm text-sm text-slate-600">
        {text}
      </p>

    </div>

  );

}