import React from "react";
import ChatBot from "./components/ChatBot";
import {
  Users, FileText, IndianRupee, Bell, Search,
  TrendingUp, ChevronRight, Award, Leaf, GraduationCap,
  HeartPulse, Home, Shield
} from "lucide-react";

const stats = [
  { label: "Active Schemes",   value: "142",    icon: FileText,   color: "bg-blue-50 text-blue-600" },
  { label: "Beneficiaries",    value: "4.2 Cr",  icon: Users,      color: "bg-emerald-50 text-emerald-600" },
  { label: "Funds Disbursed",  value: "₹18,400 Cr", icon: IndianRupee, color: "bg-violet-50 text-violet-600" },
  { label: "Pending Requests", value: "3,821",  icon: Bell,       color: "bg-amber-50 text-amber-600" },
];

const schemes = [
  {
    id: 1,
    title: "PM Kisan Samman Nidhi",
    category: "Agriculture",
    icon: Leaf,
    color: "bg-emerald-100 text-emerald-700",
    badge: "bg-emerald-50 text-emerald-700 border-emerald-200",
    desc: "₹6,000/year direct income support to small & marginal farmers in 3 instalments.",
    beneficiaries: "11.8 Cr",
    status: "Active",
  },
  {
    id: 2,
    title: "National Scholarship Portal",
    category: "Education",
    icon: GraduationCap,
    color: "bg-blue-100 text-blue-700",
    badge: "bg-blue-50 text-blue-700 border-blue-200",
    desc: "Pre & post matric scholarships for SC/ST/OBC students from Class 1 to PG level.",
    beneficiaries: "2.1 Cr",
    status: "Active",
  },
  {
    id: 3,
    title: "Ayushman Bharat PM-JAY",
    category: "Health",
    icon: HeartPulse,
    color: "bg-rose-100 text-rose-700",
    badge: "bg-rose-50 text-rose-700 border-rose-200",
    desc: "Health coverage up to ₹5 lakh per family per year for secondary & tertiary hospitalisation.",
    beneficiaries: "55 Cr",
    status: "Active",
  },
  {
    id: 4,
    title: "PM Awas Yojana",
    category: "Housing",
    icon: Home,
    color: "bg-orange-100 text-orange-700",
    badge: "bg-orange-50 text-orange-700 border-orange-200",
    desc: "Affordable housing for urban & rural poor. Subsidy up to ₹2.67 lakh on home loans.",
    beneficiaries: "3.4 Cr",
    status: "Active",
  },
  {
    id: 5,
    title: "PM YASASVI",
    category: "Education",
    icon: Award,
    color: "bg-indigo-100 text-indigo-700",
    badge: "bg-indigo-50 text-indigo-700 border-indigo-200",
    desc: "Merit-based scholarship for OBC/EBC/DNT students in Classes 9–12 worth ₹75,000–₹1,25,000.",
    beneficiaries: "15 L",
    status: "Active",
  },
  {
    id: 6,
    title: "Pradhan Mantri Jeevan Jyoti",
    category: "Insurance",
    icon: Shield,
    color: "bg-teal-100 text-teal-700",
    badge: "bg-teal-50 text-teal-700 border-teal-200",
    desc: "Life insurance cover of ₹2 lakh at just ₹436/year for ages 18–50.",
    beneficiaries: "16.2 Cr",
    status: "Active",
  },
];

export default function App() {
  return (
    <div className="min-h-screen bg-slate-100 font-sans">

      {/* Top Nav */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
              <span className="text-white text-sm font-bold">G</span>
            </div>
            <span className="font-semibold text-slate-800 text-lg tracking-tight">GovScheme Portal</span>
          </div>

          <div className="hidden md:flex items-center gap-1 bg-slate-100 rounded-xl px-4 py-2 w-72">
            <Search size={15} className="text-slate-400 shrink-0" />
            <input
              type="text"
              placeholder="Search schemes..."
              className="bg-transparent text-sm text-slate-600 outline-none w-full placeholder:text-slate-400 ml-2"
            />
          </div>

          <div className="flex items-center gap-3">
            <button className="relative p-2 rounded-xl hover:bg-slate-100 transition-colors">
              <Bell size={18} className="text-slate-500" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-rose-500 rounded-full" />
            </button>
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white text-xs font-semibold">
              A
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">

        {/* Hero */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-slate-800">
            Welcome back 👋
          </h1>
          <p className="text-slate-500 text-sm mt-1">
            Explore and track government welfare schemes across India.
          </p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {stats.map((s) => (
            <div
              key={s.label}
              className="bg-white rounded-2xl p-5 border border-slate-200 flex items-start gap-4 hover:shadow-md transition-shadow"
            >
              <div className={`${s.color} p-2.5 rounded-xl`}>
                <s.icon size={18} />
              </div>
              <div>
                <p className="text-xl font-bold text-slate-800">{s.value}</p>
                <p className="text-xs text-slate-500 mt-0.5">{s.label}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Trend Banner */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl p-6 mb-8 flex items-center justify-between">
          <div>
            <p className="text-blue-100 text-xs font-medium uppercase tracking-widest mb-1">Spotlight</p>
            <h2 className="text-white text-lg font-bold">DBT payments up 18% this quarter</h2>
            <p className="text-blue-200 text-sm mt-1">
              Direct Benefit Transfer reaching more beneficiaries than ever.
            </p>
          </div>
          <div className="hidden md:flex items-center gap-2 bg-white/20 hover:bg-white/30 transition cursor-pointer text-white text-sm font-medium px-4 py-2 rounded-xl">
            <TrendingUp size={16} />
            View Report
          </div>
        </div>

        {/* Schemes Grid */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-semibold text-slate-800">Popular Schemes</h2>
          <button className="text-blue-600 text-sm font-medium flex items-center gap-1 hover:underline">
            View all <ChevronRight size={14} />
          </button>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {schemes.map((scheme) => (
            <div
              key={scheme.id}
              className="bg-white rounded-2xl p-5 border border-slate-200 hover:shadow-lg hover:-translate-y-0.5 transition-all duration-200 flex flex-col group cursor-pointer"
            >
              <div className="flex items-start justify-between mb-3">
                <div className={`${scheme.color} p-2.5 rounded-xl`}>
                  <scheme.icon size={18} />
                </div>
                <span className={`text-xs font-medium px-2.5 py-1 rounded-lg border ${scheme.badge}`}>
                  {scheme.category}
                </span>
              </div>

              <h3 className="font-semibold text-slate-800 text-sm leading-snug mb-2 group-hover:text-blue-600 transition-colors">
                {scheme.title}
              </h3>
              <p className="text-slate-500 text-xs leading-relaxed flex-1 mb-4">
                {scheme.desc}
              </p>

              <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                <div>
                  <p className="text-[10px] text-slate-400 uppercase tracking-wider">Beneficiaries</p>
                  <p className="text-sm font-semibold text-slate-700">{scheme.beneficiaries}</p>
                </div>
                <span className="flex items-center gap-1 text-xs text-emerald-600 bg-emerald-50 px-2.5 py-1 rounded-full font-medium">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 inline-block" />
                  {scheme.status}
                </span>
              </div>
            </div>
          ))}
        </div>

      </main>

      {/* ChatBot */}
      <ChatBot />
    </div>
  );
}
