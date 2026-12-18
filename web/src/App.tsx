import React, { useEffect, useState } from 'react';
import { Header } from './components/Header';
import { Hero } from './components/Hero';
import { CommoditiesSection } from './components/CommoditiesSection';
import { FirstMileHub } from './components/FirstMileHub';
import { NetworkExplorer } from './components/NetworkExplorer';
import { GlobalTradeDealDesk } from './components/GlobalTradeDealDesk';
import { LogisticsSection } from './components/LogisticsSection';
import { FarmerSupplyPortalSection } from './components/FarmerSupplyPortalSection';
import { VillagesSection } from './components/VillagesSection';
import { TradeUpdatesSection } from './components/TradeUpdatesSection';
import { RfqModal } from './components/RfqModal';
import { FarmerOptInModal } from './components/FarmerOptInModal';
import { Footer } from './components/Footer';
import { Commodity } from './data/commodities';
import { GlobalTradeSector } from './data/globalTradeSectors';
import { FarmerLangCode } from './data/farmerTranslations';

export function App() {
  const [isRfqOpen, setIsRfqOpen] = useState(false);
  const [selectedCommodity, setSelectedCommodity] = useState<Commodity | null>(null);
  const [selectedTradeProduct, setSelectedTradeProduct] = useState<string | null>(null);
  const [farmerLang, setFarmerLang] = useState<FarmerLangCode>('te');
  const [isFarmerOpen, setIsFarmerOpen] = useState(false);
  const [farmerRefTag, setFarmerRefTag] = useState('Direct Web / QR Flyer');

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const qLang = params.get('lang');
    const qRef = params.get('ref');
    if (qLang === 'te' || qLang === 'kn' || qLang === 'ta' || qLang === 'en') {
      setFarmerLang(qLang);
    }
    if (qRef) {
      setFarmerRefTag(`QR Ref: ${qRef.slice(0, 40)}`);
    }
    if (qLang || window.location.hash === '#farmer-sell') {
      setTimeout(() => {
        document.getElementById('farmer-sell')?.scrollIntoView({ behavior: 'smooth' });
      }, 150);
    }
  }, []);

  const handleOpenRfq = (commodity?: Commodity) => {
    setSelectedTradeProduct(null);
    setSelectedCommodity(commodity || null);
    setIsRfqOpen(true);
  };

  const handleOpenTradeSectorRfq = (sector: GlobalTradeSector) => {
    setSelectedCommodity(null);
    setSelectedTradeProduct(sector.rfqProductName);
    setIsRfqOpen(true);
  };

  const handleCloseRfq = () => {
    setIsRfqOpen(false);
    setSelectedCommodity(null);
    setSelectedTradeProduct(null);
  };

  const handleOpenFarmerModal = (refTag?: string) => {
    if (refTag) setFarmerRefTag(`Portal / Flyer (${refTag})`);
    setIsFarmerOpen(true);
  };

  return (
    <div className="min-h-screen flex flex-col bg-white text-slate-900 font-sans selection:bg-emerald-600 selection:text-white">
      {/* Sticky Header */}
      <Header
        onOpenRfq={() => handleOpenRfq()}
        onOpenFarmer={() => handleOpenFarmerModal('Header Nav')}
      />

      {/* Main Content */}
      <main className="flex-grow">
        {/* Hero Section */}
        <Hero
          onOpenRfq={() => handleOpenRfq()}
          onOpenFarmer={() => handleOpenFarmerModal('Hero Banner')}
        />

        {/* 100% Dry Commodities Catalog */}
        <CommoditiesSection onSelectCommodity={(c) => handleOpenRfq(c)} />

        {/* 1-Acre First Mile Processing Hub at Gooty */}
        <FirstMileHub />

        {/* 231,285+ Verified Commercial Off-Takers Explorer (135 Strategic Tiers) */}
        <NetworkExplorer />

        {/* India-Canada CEPA & India-USA Multi-Sector EXIM Trade Desk */}
        <GlobalTradeDealDesk onSelectTradeSector={handleOpenTradeSectorRfq} />

        {/* Highway Arteries & Logistics Advantage */}
        <LogisticsSection />

        {/* 4-State Direct Farmer & FPO Supply Registration + Printable QR Poster */}
        <FarmerSupplyPortalSection
          language={farmerLang}
          onLanguageChange={setFarmerLang}
          onOpenFarmerModal={handleOpenFarmerModal}
        />

        {/* 24 Gooty Mandal Dryland Villages */}
        <VillagesSection />

        {/* Daily Live Trade Updates & Promo Reels Feed */}
        <TradeUpdatesSection onOpenRfq={() => handleOpenRfq()} />
      </main>

      {/* Footer */}
      <Footer />

      {/* RFQ / Sample Request Modal */}
      <RfqModal
        isOpen={isRfqOpen}
        onClose={handleCloseRfq}
        selectedCommodity={selectedCommodity}
        selectedProductLabel={selectedTradeProduct}
      />

      {/* 4-Language Consent-Based Farmer & FPO Harvest Intake Modal */}
      <FarmerOptInModal
        isOpen={isFarmerOpen}
        onClose={() => setIsFarmerOpen(false)}
        language={farmerLang}
        onLanguageChange={setFarmerLang}
        referralSource={farmerRefTag}
      />
    </div>
  );
}

export default App;
