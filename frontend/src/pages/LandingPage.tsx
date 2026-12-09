import {
  Activity,
  ArrowRight,
  Award,
  BarChart3,
  Brain,
  CheckCircle2,
  Compass,
  HeartHandshake,
  QrCode,
  ShieldAlert,
  ShieldCheck,
  Users,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { Navbar } from '../components/Navbar'

export function LandingPage() {
  return (
    <div className="min-h-screen bg-navy-900 text-slate-100">
      <Navbar />

      {/* 1. Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-800/70">
        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8 lg:py-24">
          <div className="grid gap-12 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-tealaccent-500/30 bg-tealaccent-500/10 px-3.5 py-1 text-xs font-semibold text-tealaccent-400">
                <ShieldCheck className="h-3.5 w-3.5" />
                National Athlete Opportunity, Intelligence &amp; Development Network
              </div>
              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-[1.1]">
                Every Talent Deserves a Chance.{' '}
                <span className="text-electric-400">Every Athlete Deserves a Future.</span>
              </h1>
              <p className="text-lg text-slate-300 max-w-2xl leading-relaxed">
                ATHLETIX unifies athletes, parents, verified coaches, academies, sponsors, safety officers,
                and sports authorities in one transparent ecosystem built for India&apos;s grassroots and elite talent.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link to="/register" className="btn-primary px-6 py-3 text-base">
                  Create Athlete or Partner Account <ArrowRight className="h-4 w-4" />
                </Link>
                <Link to="/login" className="btn-secondary px-6 py-3 text-base">
                  Explore 9 Role Demo Accounts
                </Link>
                <Link to="/passport/ATH-IND-MH-0001" className="btn-teal px-5 py-3 text-base">
                  <QrCode className="h-4 w-4" /> Verify Sample Passport
                </Link>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="card-surface p-6 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <div className="text-xs uppercase tracking-wider text-tealaccent-400 font-semibold">
                      Digital Athlete Passport
                    </div>
                    <div className="text-lg font-bold text-white">ATH-IND-MH-0001</div>
                  </div>
                  <span className="rounded-full bg-tealaccent-500/15 border border-tealaccent-500/40 px-3 py-1 text-xs font-semibold text-tealaccent-400">
                    Fully Verified Athlete
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div className="rounded-lg bg-navy-900 p-3 border border-slate-800">
                    <div className="text-slate-400">Primary Sport</div>
                    <div className="font-semibold text-white mt-0.5">Athletics (100m / 200m)</div>
                  </div>
                  <div className="rounded-lg bg-navy-900 p-3 border border-slate-800">
                    <div className="text-slate-400">Region</div>
                    <div className="font-semibold text-white mt-0.5">Satara, Maharashtra (Rural)</div>
                  </div>
                  <div className="rounded-lg bg-navy-900 p-3 border border-slate-800">
                    <div className="text-slate-400">Coach Endorsement</div>
                    <div className="font-semibold text-electric-400 mt-0.5">NIS Level 2 Verified</div>
                  </div>
                  <div className="rounded-lg bg-navy-900 p-3 border border-slate-800">
                    <div className="text-slate-400">Privacy Control</div>
                    <div className="font-semibold text-tealaccent-400 mt-0.5">Athlete-Controlled QR</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Project Mission */}
      <section id="mission" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="max-w-3xl">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">Our Mission: Solving Systemic Barriers in Indian Sports</h2>
          <p className="mt-4 text-slate-300 leading-relaxed">
            Millions of promising athletes drop out not from lack of ability, but because of unverified credentials,
            financial strain, absent coaching in rural districts, parental fear over education and safety, and fragmented
            opportunity discovery. ATHLETIX replaces guesswork with verified digital infrastructure.
          </p>
        </div>
      </section>

      {/* 3. How ATHLETIX Works */}
      <section className="border-y border-slate-800/70 bg-navy-850/60">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
          <h2 className="text-2xl sm:text-3xl font-bold text-white mb-10">How ATHLETIX Works</h2>
          <div className="grid gap-6 md:grid-cols-4">
            {[
              { step: '01', title: 'Register & Verify', desc: 'Athletes, coaches, academies, and sponsors verify identity and credentials with human Verification Officers.' },
              { step: '02', title: 'Train & Analyze', desc: 'Connect with verified coaches, log sessions, and run explainable OpenCV/MediaPipe video movement checks.' },
              { step: '03', title: 'Engage Families Safely', desc: 'Share structured academic-sport plans with parents and activate consent-based Women Athlete Safety tools.' },
              { step: '04', title: 'Unlock Opportunities', desc: 'Match with scholarships, trials, CSR sponsorships, shared equipment, and long-term career pathways.' },
            ].map((item) => (
              <div key={item.step} className="card-surface p-5 space-y-2">
                <div className="text-xs font-bold text-electric-400">STEP {item.step}</div>
                <h3 className="text-base font-semibold text-white">{item.title}</h3>
                <p className="text-sm text-slate-400">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 4. Platform Capabilities */}
      <section id="capabilities" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-white mb-8">Unified Platform Capabilities</h2>
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {[
            { icon: <QrCode className="h-5 w-5 text-electric-400" />, title: 'Digital Athlete Passport', desc: 'Tamper-aware QR profile with granular athlete-controlled privacy toggles.' },
            { icon: <CheckCircle2 className="h-5 w-5 text-tealaccent-400" />, title: 'Multi-Stage Verification', desc: 'Human officer review queue with advisory checksum duplicate detection.' },
            { icon: <Brain className="h-5 w-5 text-electric-400" />, title: 'AI Movement Intelligence', desc: 'Modular OpenCV & MediaPipe pose analysis that supports coaches transparently.' },
            { icon: <ShieldAlert className="h-5 w-5 text-tealaccent-400" />, title: 'Women Athlete Safety', desc: 'Simulated SOS, Safe Journey check-ins, and strictly isolated officer case handling.' },
            { icon: <Users className="h-5 w-5 text-electric-400" />, title: 'Parent Connect', desc: 'Education balance planner, Convince with Confidence proposals, and coach meetings.' },
            { icon: <BarChart3 className="h-5 w-5 text-tealaccent-400" />, title: 'Government Gap Map', desc: 'Jurisdiction-scoped district participation and infrastructure gap analytics.' },
          ].map((cap) => (
            <div key={cap.title} className="card-surface p-6 space-y-3">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-lg bg-navy-900 border border-slate-800">
                {cap.icon}
              </div>
              <h3 className="text-lg font-semibold text-white">{cap.title}</h3>
              <p className="text-sm text-slate-400">{cap.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 5. Athlete Opportunities & 6. Safety + 7. AI + 8. Parent + 9. Sponsor */}
      <section className="border-t border-slate-800/70 bg-navy-850/40">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8 grid gap-8 lg:grid-cols-2">
          <div className="card-surface p-6 space-y-3">
            <div className="flex items-center gap-2 text-electric-400 text-sm font-semibold">
              <Award className="h-4 w-4" /> Athlete Opportunities &amp; Resource Exchange
            </div>
            <h3 className="text-xl font-bold text-white">Scholarships, Trials &amp; Free Gear Sharing</h3>
            <p className="text-sm text-slate-300">
              Discover verified district, state, and national trials with selection stage tracking, scholarship checklists
              with explicit source citations, unused academy track slots, and free Sports Resource Exchange equipment.
            </p>
          </div>

          <div id="safety" className="card-surface p-6 space-y-3">
            <div className="flex items-center gap-2 text-tealaccent-400 text-sm font-semibold">
              <ShieldAlert className="h-4 w-4" /> Safety and Support
            </div>
            <h3 className="text-xl font-bold text-white">Confidential Protection Built for Women Athletes</h3>
            <p className="text-sm text-slate-300">
              Safe Journey ETA check-ins, consent-gated location sharing, trusted contacts, simulated demo SOS, and
              confidential incident reports strictly visible only to authorized Safety Officers—never exposed to sponsors or coaches.
            </p>
          </div>

          <div className="card-surface p-6 space-y-3">
            <div className="flex items-center gap-2 text-electric-400 text-sm font-semibold">
              <Activity className="h-4 w-4" /> AI Intelligence
            </div>
            <h3 className="text-xl font-bold text-white">Explainable Computer Vision Supporting Coaches</h3>
            <p className="text-sm text-slate-300">
              Upload sprint or weightlifting clips for measurable frame kinematics, left-right balance symmetry, and
              session comparisons—explicitly labeled with analysis mode and limitations, never fabricated.
            </p>
          </div>

          <div id="parents" className="card-surface p-6 space-y-3">
            <div className="flex items-center gap-2 text-tealaccent-400 text-sm font-semibold">
              <HeartHandshake className="h-4 w-4" /> Parent Engagement &amp; Sponsor Ecosystem
            </div>
            <h3 className="text-xl font-bold text-white">Informed Family Trust &amp; Transparent CSR Impact</h3>
            <p className="text-sm text-slate-300">
              Families review verified coaches, academic-sport schedules, and alternative careers via Parent Connect,
              while verified CSR sponsors track athlete-accepted offers and milestone evidence transparently.
            </p>
          </div>
        </div>
      </section>

      {/* 10. Call-to-Action */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="card-surface p-8 sm:p-12 flex flex-col md:flex-row md:items-center md:justify-between gap-6 border-electric-500/30">
          <div className="space-y-2 max-w-xl">
            <h2 className="text-2xl sm:text-3xl font-bold text-white">Ready to experience the full ATHLETIX network?</h2>
            <p className="text-slate-300 text-sm">
              Sign in with one of the 9 fictional role demo accounts or register a new profile to test end-to-end workflows.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link to="/login" className="btn-primary px-6 py-3">
              Launch Demo Console <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/register" className="btn-secondary px-6 py-3">
              Register New Account
            </Link>
          </div>
        </div>
      </section>

      {/* 11. Footer */}
      <footer className="border-t border-slate-800/80 bg-navy-950 py-8">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-400">
          <div className="flex items-center gap-2">
            <Compass className="h-4 w-4 text-electric-400" />
            <span>ATHLETIX — National Athlete Opportunity, Intelligence &amp; Development Network</span>
          </div>
          <div>Demo SOS, Demo CSR commitments &amp; offline CV baseline are transparently labeled.</div>
        </div>
      </footer>
    </div>
  )
}
