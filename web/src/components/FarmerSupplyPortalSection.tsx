import React, { useId, useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { CheckCircle2, MapPin, PhoneCall, Printer, QrCode, Sprout } from 'lucide-react';
import { FARMER_LOCALES, FarmerLangCode } from '../data/farmerTranslations';

interface FarmerSupplyPortalSectionProps {
  language: FarmerLangCode;
  onLanguageChange: (lang: FarmerLangCode) => void;
  onOpenFarmerModal: (refTag?: string) => void;
}

export const FarmerSupplyPortalSection: React.FC<FarmerSupplyPortalSectionProps> = ({
  language,
  onLanguageChange,
  onOpenFarmerModal,
}) => {
  const uid = useId();
  const copy = FARMER_LOCALES[language];
  const [partnerTag, setPartnerTag] = useState('GOOTY_HUB');

  const safeTag = partnerTag.trim().replace(/[^a-zA-Z0-9_-]/g, '').slice(0, 32) || 'GOOTY_HUB';
  const qrLandingUrl = `https://onsfc-agri-solutions.rakeshleela5.workers.dev/?lang=${language}&ref=${safeTag}#farmer-sell`;

  return (
    <section
      id="farmer-sell"
      aria-labelledby={`${uid}-sec-title`}
      className="py-20 bg-gradient-to-b from-amber-50/70 via-white to-emerald-50/50 border-b border-slate-200"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          {/* Left Column: 4-Language Crop Origin Info + Farmer Registration CTA */}
          <div className="lg:col-span-7 space-y-6 no-print">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-100 border border-amber-300 text-amber-900 text-xs font-bold uppercase tracking-wider">
              <Sprout className="w-4 h-4 text-emerald-700" />
              <span>{copy.badge}</span>
            </div>

            {/* Native fieldset/legend radio switcher for 4 Indian languages */}
            <fieldset className="rounded-2xl border border-emerald-200 bg-white p-3.5 shadow-sm">
              <legend className="px-2 text-xs font-bold uppercase tracking-wider text-emerald-900">
                {copy.langLegend}
              </legend>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1">
                {(['te', 'kn', 'ta', 'en'] as FarmerLangCode[]).map((code) => {
                  const rid = `${uid}-sec-lang-${code}`;
                  return (
                    <div
                      key={code}
                      className={`flex items-center gap-2 rounded-xl border px-3 py-2 min-h-[44px] transition-colors ${
                        language === code
                          ? 'bg-emerald-700 border-emerald-700 text-white'
                          : 'bg-slate-50 border-slate-200 text-slate-800 hover:border-emerald-400'
                      }`}
                    >
                      <input
                        type="radio"
                        id={rid}
                        name="section_farmer_lang"
                        value={code}
                        checked={language === code}
                        onChange={() => onLanguageChange(code)}
                        className="h-4 w-4 accent-amber-400"
                      />
                      <label htmlFor={rid} className="text-xs sm:text-sm font-bold cursor-pointer select-none">
                        {FARMER_LOCALES[code].nativeName}
                      </label>
                    </div>
                  );
                })}
              </div>
            </fieldset>

            <div>
              <h2
                id={`${uid}-sec-title`}
                className="text-2xl sm:text-4xl font-extrabold font-serif text-slate-900 leading-tight"
              >
                {copy.sectionTitle}
              </h2>
              <p className="text-slate-700 mt-3 text-base leading-relaxed">
                {copy.sectionSubtitle}
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {copy.popularCropsByBelt.map((item) => (
                <div
                  key={item.region}
                  className="bg-white rounded-2xl border border-emerald-200 p-4 shadow-sm space-y-1.5"
                >
                  <div className="flex items-center gap-1.5 text-xs font-extrabold text-emerald-800">
                    <MapPin className="w-3.5 h-3.5 text-emerald-700 shrink-0" />
                    <span>{item.region}</span>
                  </div>
                  <p className="text-xs text-slate-700 font-medium leading-snug">
                    {item.crops}
                  </p>
                </div>
              ))}
            </div>

            <div className="bg-emerald-950 text-white rounded-2xl p-6 shadow-md space-y-4">
              <div className="text-xs font-bold uppercase tracking-wider text-amber-300">
                {copy.statesServed}
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-emerald-100">
                <div className="flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{copy.posterBenefit1}</span>
                </div>
                <div className="flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{copy.posterBenefit2}</span>
                </div>
              </div>
              <div className="pt-1 flex flex-col sm:flex-row gap-3">
                <button
                  type="button"
                  onClick={() => onOpenFarmerModal(safeTag)}
                  className="bg-gradient-to-r from-amber-400 to-amber-500 hover:from-amber-500 hover:to-amber-600 text-slate-950 font-extrabold px-6 py-3.5 rounded-xl shadow transition-all flex items-center justify-center gap-2 text-sm sm:text-base min-h-[48px]"
                >
                  <PhoneCall className="w-5 h-5" />
                  <span>{copy.ctaButton}</span>
                </button>
              </div>
            </div>
          </div>

          {/* Right Column: Printable Village Seed-Shop / APMC Mandi Counter QR Flyer */}
          <div className="lg:col-span-5">
            <div className="no-print mb-3 bg-white rounded-xl border border-slate-200 p-3 flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2">
              <label htmlFor={`${uid}-ref-tag`} className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                <QrCode className="w-4 h-4 text-emerald-700" />
                <span>Shop / FPO Ref Code:</span>
              </label>
              <input
                id={`${uid}-ref-tag`}
                type="text"
                maxLength={32}
                value={partnerTag}
                onChange={(e) => setPartnerTag(e.target.value)}
                placeholder="e.g. ANANTAPUR_SEEDS"
                className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-mono text-slate-900 bg-slate-50"
              />
            </div>

            <div className="printable-qr-poster bg-white rounded-3xl border-2 border-emerald-700 shadow-xl overflow-hidden">
              <div className="bg-gradient-to-r from-emerald-800 to-emerald-950 text-white px-6 py-5 text-center">
                <div className="text-[11px] font-bold uppercase tracking-widest text-amber-300 mb-1">
                  ONSFC AGRI SOLUTIONS PRIVATE LIMITED • NH-44 HUB
                </div>
                <h3 className="text-lg sm:text-xl font-extrabold font-serif leading-snug">
                  {copy.posterTitle}
                </h3>
                <p className="text-xs text-emerald-100 mt-1.5 font-semibold">
                  {copy.posterSubtitle}
                </p>
              </div>

              <div className="p-6 text-center space-y-4">
                <p className="text-xs sm:text-sm font-bold text-slate-800">
                  {copy.posterScanPrompt}
                </p>

                <div className="inline-block bg-white p-3 rounded-2xl border-2 border-emerald-200 shadow-inner">
                  <QRCodeSVG value={qrLandingUrl} size={172} level="M" includeMargin />
                </div>

                <div className="text-[11px] font-mono text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-lg py-1.5 px-3 inline-block">
                  Ref: {safeTag} • Helpline / WhatsApp: +91 8558 277100
                </div>

                <ul className="text-left text-xs text-slate-700 space-y-2 border-t border-slate-200 pt-4">
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                    <span>{copy.posterBenefit1}</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                    <span>{copy.posterBenefit2}</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                    <span>{copy.posterBenefit3}</span>
                  </li>
                </ul>

                <div className="no-print pt-2">
                  <button
                    type="button"
                    onClick={() => window.print()}
                    className="w-full bg-slate-900 hover:bg-slate-800 text-white font-bold py-3 px-4 rounded-xl text-xs sm:text-sm flex items-center justify-center gap-2 transition-colors min-h-[48px]"
                  >
                    <Printer className="w-4 h-4 text-amber-300" />
                    <span>{copy.posterPrintBtn}</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
