import React, { useEffect, useId, useRef, useState } from 'react';
import { CheckCircle2, Loader2, MessageSquare, PhoneCall, Sprout, X } from 'lucide-react';
import { FARMER_LOCALES, FarmerLangCode } from '../data/farmerTranslations';
import { submitFarmerOptIn } from '../lib/supabase';

interface FarmerOptInModalProps {
  isOpen: boolean;
  onClose: () => void;
  language: FarmerLangCode;
  onLanguageChange: (lang: FarmerLangCode) => void;
  referralSource?: string;
}

const STATES = ['Andhra Pradesh', 'Telangana', 'Karnataka', 'Tamil Nadu', 'Puducherry'];

export const FarmerOptInModal: React.FC<FarmerOptInModalProps> = ({
  isOpen,
  onClose,
  language,
  onLanguageChange,
  referralSource = 'Direct Web / QR Flyer',
}) => {
  const copy = FARMER_LOCALES[language];
  const uid = useId();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const formRef = useRef<HTMLFormElement>(null);
  const announcerRef = useRef<HTMLDivElement>(null);
  const announceTimerRef = useRef<number | null>(null);
  const announcedSetRef = useRef<WeakSet<Element>>(new WeakSet());
  const flaggedSetRef = useRef<WeakSet<Element>>(new WeakSet());

  const [fullName, setFullName] = useState('');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [stateName, setStateName] = useState('Andhra Pradesh');
  const [districtMandal, setDistrictMandal] = useState('');
  const [villageName, setVillageName] = useState('');
  const [primaryCrops, setPrimaryCrops] = useState('');
  const [estimatedQuantity, setEstimatedQuantity] = useState('');
  const [readyTimeframe, setReadyTimeframe] = useState(copy.timeframes[0]);
  const [consentAgreed, setConsentAgreed] = useState(false);
  const [honeypot, setHoneypot] = useState('');

  const [submitting, setSubmitting] = useState(false);
  const [submittedInfo, setSubmittedInfo] = useState<{
    leadId: string;
    message: string;
    whatsappUrl: string;
  } | null>(null);

  useEffect(() => {
    setReadyTimeframe(FARMER_LOCALES[language].timeframes[0]);
  }, [language]);

  // Open/close native <dialog> via showModal() so browser handles top layer, inertness & Esc
  useEffect(() => {
    const dlg = dialogRef.current;
    if (!dlg) return;
    if (isOpen && !dlg.open) {
      dlg.showModal();
    } else if (!isOpen && dlg.open) {
      dlg.close();
    }
  }, [isOpen]);

  // Listen to native dialog close event & implement fallback light-dismiss where closedBy lacks support
  useEffect(() => {
    const dlg = dialogRef.current;
    if (!dlg) return;

    const handleClose = () => {
      dlg.returnValue = '';
      onClose();
    };
    dlg.addEventListener('close', handleClose);

    const hasClosedBy = 'closedBy' in HTMLDialogElement.prototype;
    let pressedOutside = false;
    const isOutside = (e: PointerEvent) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    const onPointerDown = (e: PointerEvent) => {
      pressedOutside = isOutside(e);
    };
    const onPointerUp = (e: PointerEvent) => {
      if (pressedOutside && isOutside(e)) dlg.close();
      pressedOutside = false;
    };

    if (!hasClosedBy) {
      dlg.addEventListener('pointerdown', onPointerDown);
      dlg.addEventListener('pointerup', onPointerUp);
    }

    return () => {
      dlg.removeEventListener('close', handleClose);
      if (!hasClosedBy) {
        dlg.removeEventListener('pointerdown', onPointerDown);
        dlg.removeEventListener('pointerup', onPointerUp);
      }
      if (announceTimerRef.current) {
        window.clearTimeout(announceTimerRef.current);
      }
    };
  }, [onClose]);

  const linkErrorDesc = (el: HTMLElement, shown: boolean) => {
    const errId = el.dataset.error;
    if (!errId) return;
    const ids = (el.getAttribute('aria-describedby') || '')
      .split(/\s+/)
      .filter((id) => id && id !== errId);
    if (shown) ids.push(errId);
    if (ids.length) el.setAttribute('aria-describedby', ids.join(' '));
    else el.removeAttribute('aria-describedby');
  };

  const announceError = (el: HTMLElement) => {
    const errId = el.dataset.error;
    const errNode = errId ? document.getElementById(errId) : null;
    if (!errNode || !announcerRef.current) return;
    if (announceTimerRef.current) window.clearTimeout(announceTimerRef.current);
    announcerRef.current.textContent = '';
    announceTimerRef.current = window.setTimeout(() => {
      if (announcerRef.current) {
        announcerRef.current.textContent = (errNode.textContent || '').replace(/\s+/g, ' ').trim();
      }
    }, 500);
  };

  const syncFieldAria = (el: HTMLInputElement | HTMLSelectElement, announce = false) => {
    const invalid = !el.validity.valid;
    const usesNativeUserInvalid = CSS.supports('selector(:user-invalid)');
    if (invalid) {
      if (!usesNativeUserInvalid) {
        el.classList.add('user-invalid-fallback');
        el.classList.remove('user-valid-fallback');
      }
      if (announce && !announcedSetRef.current.has(el)) {
        announceError(el);
        announcedSetRef.current.add(el);
      }
      el.setAttribute('aria-invalid', 'true');
      linkErrorDesc(el, true);
      flaggedSetRef.current.add(el);
    } else if (flaggedSetRef.current.has(el) || el.getAttribute('aria-invalid') !== 'true') {
      if (!usesNativeUserInvalid) {
        el.classList.remove('user-invalid-fallback');
        el.classList.add('user-valid-fallback');
      }
      el.setAttribute('aria-invalid', 'false');
      linkErrorDesc(el, false);
      flaggedSetRef.current.delete(el);
      announcedSetRef.current.delete(el);
    }
  };

  const handleResetModal = () => {
    setSubmittedInfo(null);
    setFullName('');
    setPhoneNumber('');
    setDistrictMandal('');
    setVillageName('');
    setPrimaryCrops('');
    setEstimatedQuantity('');
    setConsentAgreed(false);
    formRef.current?.reset();
    dialogRef.current?.close();
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (honeypot) return;

    const form = e.currentTarget;
    if (!form.checkValidity()) {
      const invalidEl = form.querySelector<HTMLInputElement | HTMLSelectElement>(':invalid');
      form.querySelectorAll<HTMLInputElement | HTMLSelectElement>('input, select').forEach((el) => {
        if (!el.validity.valid) {
          announcedSetRef.current.add(el);
          syncFieldAria(el, false);
        }
      });
      invalidEl?.focus();
      return;
    }

    setSubmitting(true);
    try {
      const result = await submitFarmerOptIn({
        full_name: fullName.trim(),
        phone_number: phoneNumber.trim(),
        preferred_language: FARMER_LOCALES[language].nativeName,
        state_name: stateName,
        district_mandal: districtMandal.trim(),
        village_name: villageName.trim(),
        primary_crops: primaryCrops.trim(),
        estimated_quantity: estimatedQuantity.trim(),
        ready_timeframe: readyTimeframe,
        referral_source: referralSource,
        consent_agreed: consentAgreed,
      });
      setSubmittedInfo(result);
    } finally {
      setSubmitting(false);
    }
  };

  const headingId = `${uid}-farmer-heading`;

  return (
    <dialog
      ref={dialogRef}
      {...({ closedby: 'any' } as any)}
      aria-labelledby={headingId}
      className="m-auto w-full max-w-2xl rounded-3xl border border-emerald-200 bg-white p-0 text-slate-900 shadow-2xl max-h-[92vh] overflow-y-auto custom-scrollbar"
    >
      <div className="p-6 sm:p-8 relative">
        <div ref={announcerRef} aria-live="polite" className="visually-hidden" />

        <button
          type="button"
          onClick={() => dialogRef.current?.close()}
          aria-label={copy.closeLabel}
          className="absolute right-5 top-5 rounded-full p-2.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900 focus-visible:outline focus-visible:outline-2 focus-visible:outline-emerald-700"
        >
          <X className="w-6 h-6" />
        </button>

        {!submittedInfo ? (
          <div>
            <div className="pr-10 mb-5">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-bold mb-2">
                <Sprout className="w-4 h-4 text-emerald-700" />
                <span>{copy.badge}</span>
              </div>
              <h1 id={headingId} className="text-xl sm:text-2xl font-extrabold font-serif text-slate-900">
                {copy.modalTitle}
              </h1>
              <p className="text-sm text-slate-600 mt-1">{copy.modalSubtitle}</p>
            </div>

            <form
              ref={formRef}
              onSubmit={handleSubmit}
              aria-labelledby={headingId}
              className="space-y-5"
            >
              {/* Accessible honeypot field hidden from screen readers and keyboard tabs */}
              <input
                type="text"
                name="website_company"
                value={honeypot}
                onChange={(e) => setHoneypot(e.target.value)}
                tabIndex={-1}
                aria-hidden="true"
                autoComplete="off"
                className="visually-hidden"
              />

              {/* 4-option radio group inside fieldset/legend (forms guidance: 2-5 options = radio) */}
              <fieldset className="rounded-2xl border border-slate-200 bg-slate-50 p-3.5">
                <legend className="px-1.5 text-xs font-bold uppercase tracking-wide text-slate-700">
                  {copy.langLegend}
                </legend>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1">
                  {(['te', 'kn', 'ta', 'en'] as FarmerLangCode[]).map((code) => {
                    const radioId = `${uid}-lang-${code}`;
                    return (
                      <div key={code} className="flex items-center gap-2 rounded-xl bg-white border border-slate-200 px-3 py-2 min-h-[44px]">
                        <input
                          type="radio"
                          id={radioId}
                          name="farmer_language"
                          value={code}
                          checked={language === code}
                          onChange={() => onLanguageChange(code)}
                          className="h-4 w-4 accent-emerald-700"
                        />
                        <label htmlFor={radioId} className="text-xs sm:text-sm font-semibold text-slate-800 cursor-pointer select-none">
                          {FARMER_LOCALES[code].nativeName}
                        </label>
                      </div>
                    );
                  })}
                </div>
              </fieldset>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor={`${uid}-name`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.fullNameLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                  <span id={`${uid}-name-hint`} className="block text-xs text-slate-500 mb-1.5">
                    {copy.fullNameHint}
                  </span>
                  <input
                    id={`${uid}-name`}
                    name="full_name"
                    type="text"
                    required
                    minLength={2}
                    maxLength={120}
                    autoComplete="name"
                    enterKeyHint="next"
                    autoFocus
                    aria-invalid="false"
                    aria-describedby={`${uid}-name-hint`}
                    data-error={`${uid}-name-err`}
                    placeholder={copy.fullNamePlaceholder}
                    value={fullName}
                    onChange={(e) => {
                      setFullName(e.target.value);
                      syncFieldAria(e.currentTarget);
                    }}
                    onBlur={(e) => syncFieldAria(e.currentTarget, true)}
                    onInvalid={(e) => syncFieldAria(e.currentTarget)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                  />
                  <div id={`${uid}-name-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-1">
                    <span role="img" aria-label="Error">!</span> {copy.fullNameError}
                  </div>
                </div>

                <div>
                  <label htmlFor={`${uid}-phone`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.phoneLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                  <span id={`${uid}-phone-hint`} className="block text-xs text-slate-500 mb-1.5">
                    {copy.phoneHint}
                  </span>
                  <input
                    id={`${uid}-phone`}
                    name="phone_number"
                    type="tel"
                    required
                    inputMode="numeric"
                    autoComplete="tel-national"
                    enterKeyHint="next"
                    pattern="^(?:\+?91[\s\-]*)?0?[6-9]\d{9}$"
                    aria-invalid="false"
                    aria-describedby={`${uid}-phone-hint`}
                    data-error={`${uid}-phone-err`}
                    placeholder="9848012345"
                    value={phoneNumber}
                    onChange={(e) => {
                      setPhoneNumber(e.target.value);
                      syncFieldAria(e.currentTarget);
                    }}
                    onBlur={(e) => syncFieldAria(e.currentTarget, true)}
                    onInvalid={(e) => syncFieldAria(e.currentTarget)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                  />
                  <div id={`${uid}-phone-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-1">
                    <span role="img" aria-label="Error">!</span> {copy.phoneError}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label htmlFor={`${uid}-state`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.stateLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                  <select
                    id={`${uid}-state`}
                    name="state_name"
                    required
                    value={stateName}
                    onChange={(e) => setStateName(e.target.value)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3 py-2.5 text-slate-900"
                  >
                    {STATES.map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor={`${uid}-district`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.districtLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                  <span id={`${uid}-district-hint`} className="block text-xs text-slate-500 mb-1">
                    {copy.districtHint}
                  </span>
                  <input
                    id={`${uid}-district`}
                    name="district_mandal"
                    type="text"
                    required
                    minLength={2}
                    enterKeyHint="next"
                    aria-invalid="false"
                    aria-describedby={`${uid}-district-hint`}
                    data-error={`${uid}-district-err`}
                    placeholder={copy.districtPlaceholder}
                    value={districtMandal}
                    onChange={(e) => {
                      setDistrictMandal(e.target.value);
                      syncFieldAria(e.currentTarget);
                    }}
                    onBlur={(e) => syncFieldAria(e.currentTarget, true)}
                    onInvalid={(e) => syncFieldAria(e.currentTarget)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                  />
                  <div id={`${uid}-district-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-1">
                    <span role="img" aria-label="Error">!</span> {copy.districtError}
                  </div>
                </div>

                <div>
                  <label htmlFor={`${uid}-village`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.villageLabel}
                  </label>
                  <input
                    id={`${uid}-village`}
                    name="village_name"
                    type="text"
                    enterKeyHint="next"
                    placeholder={copy.villagePlaceholder}
                    value={villageName}
                    onChange={(e) => setVillageName(e.target.value)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                  />
                </div>
              </div>

              <div>
                <label htmlFor={`${uid}-crops`} className="block text-sm font-bold text-slate-800 mb-1">
                  {copy.cropsLabel} <span aria-hidden="true" className="text-red-600">*</span>
                </label>
                <span id={`${uid}-crops-hint`} className="block text-xs text-slate-500 mb-1.5">
                  {copy.cropsHint}
                </span>
                <input
                  id={`${uid}-crops`}
                  name="primary_crops"
                  type="text"
                  required
                  minLength={2}
                  enterKeyHint="next"
                  aria-invalid="false"
                  aria-describedby={`${uid}-crops-hint`}
                  data-error={`${uid}-crops-err`}
                  placeholder={copy.cropsPlaceholder}
                  value={primaryCrops}
                  onChange={(e) => {
                    setPrimaryCrops(e.target.value);
                    syncFieldAria(e.currentTarget);
                  }}
                  onBlur={(e) => syncFieldAria(e.currentTarget, true)}
                  onInvalid={(e) => syncFieldAria(e.currentTarget)}
                  className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                />
                <div id={`${uid}-crops-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-1">
                  <span role="img" aria-label="Error">!</span> {copy.cropsError}
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor={`${uid}-qty`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.qtyLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                  <input
                    id={`${uid}-qty`}
                    name="estimated_quantity"
                    type="text"
                    required
                    minLength={1}
                    enterKeyHint="done"
                    aria-invalid="false"
                    data-error={`${uid}-qty-err`}
                    placeholder={copy.qtyPlaceholder}
                    value={estimatedQuantity}
                    onChange={(e) => {
                      setEstimatedQuantity(e.target.value);
                      syncFieldAria(e.currentTarget);
                    }}
                    onBlur={(e) => syncFieldAria(e.currentTarget, true)}
                    onInvalid={(e) => syncFieldAria(e.currentTarget)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3.5 py-2.5 text-slate-900"
                  />
                  <div id={`${uid}-qty-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-1">
                    <span role="img" aria-label="Error">!</span> {copy.qtyError}
                  </div>
                </div>

                <div>
                  <label htmlFor={`${uid}-timeframe`} className="block text-sm font-bold text-slate-800 mb-1">
                    {copy.timeframeLabel}
                  </label>
                  <select
                    id={`${uid}-timeframe`}
                    name="ready_timeframe"
                    value={readyTimeframe}
                    onChange={(e) => setReadyTimeframe(e.target.value)}
                    className="onsfc-control w-full rounded-xl border border-slate-400 bg-white px-3 py-2.5 text-slate-900"
                  >
                    {copy.timeframes.map((tf) => (
                      <option key={tf} value={tf}>{tf}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-3.5">
                <div className="flex items-start gap-3">
                  <input
                    id={`${uid}-consent`}
                    name="consent_agreed"
                    type="checkbox"
                    required
                    checked={consentAgreed}
                    aria-invalid="false"
                    data-error={`${uid}-consent-err`}
                    onChange={(e) => {
                      setConsentAgreed(e.target.checked);
                      syncFieldAria(e.currentTarget, true);
                    }}
                    onInvalid={(e) => syncFieldAria(e.currentTarget)}
                    className="mt-1 h-5 w-5 accent-emerald-700 shrink-0"
                  />
                  <label htmlFor={`${uid}-consent`} className="text-xs sm:text-sm text-slate-800 font-medium cursor-pointer leading-snug">
                    {copy.consentLabel} <span aria-hidden="true" className="text-red-600">*</span>
                  </label>
                </div>
                <div id={`${uid}-consent-err`} className="onsfc-field-error items-center gap-1.5 text-xs text-red-700 font-semibold mt-2">
                  <span role="img" aria-label="Error">!</span> {copy.consentError}
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="w-full min-h-[52px] bg-gradient-to-r from-emerald-700 to-emerald-800 hover:from-emerald-800 hover:to-emerald-900 disabled:bg-emerald-400 text-white font-bold px-6 py-3.5 rounded-xl shadow-md transition-all flex items-center justify-center gap-2 text-base"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    <span>{copy.submittingBtn}</span>
                  </>
                ) : (
                  <>
                    <PhoneCall className="w-5 h-5 text-amber-300" />
                    <span>{copy.submitBtn}</span>
                  </>
                )}
              </button>
            </form>
          </div>
        ) : (
          <div className="py-8 text-center space-y-4">
            <div className="w-16 h-16 bg-emerald-100 text-emerald-700 rounded-full flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-10 h-10" />
            </div>
            <h1 id={headingId} className="text-2xl font-extrabold font-serif text-slate-900">
              {copy.successTitle}
            </h1>
            <p className="text-sm text-slate-600 max-w-md mx-auto leading-relaxed">
              {copy.successBody}
            </p>
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-4 max-w-md mx-auto text-xs space-y-1 text-emerald-900">
              <div className="font-bold">
                Lead Ref ID: <span className="font-mono bg-white px-2 py-0.5 rounded border border-emerald-300">{submittedInfo.leadId}</span>
              </div>
              <div>{submittedInfo.message}</div>
            </div>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
              <a
                href={submittedInfo.whatsappUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-6 py-3 rounded-xl text-sm shadow-sm"
              >
                <MessageSquare className="w-4 h-4" />
                <span>{copy.whatsappSendBtn}</span>
              </a>
              <button
                type="button"
                onClick={handleResetModal}
                className="bg-slate-900 hover:bg-slate-800 text-white font-bold px-6 py-3 rounded-xl text-sm"
              >
                {copy.closeLabel}
              </button>
            </div>
          </div>
        )}
      </div>
    </dialog>
  );
};
