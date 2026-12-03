// Layout and motion adapted from Synthra AI Workspace Page · INSTALANDING.AI (MIT) · https://instalanding.ai/prompt/synthra-ai-workspace-page
import { CapabilitiesSection } from './capabilities-section'
import { FaqSection } from './faq-section'
import { FeaturesSection } from './features-section'
import { FinalCallToActionSection } from './final-call-to-action-section'
import { HeroSection } from './hero-section'
import { JourneySection } from './journey-section'
import { LandingFooter } from './landing-footer'
import { LandingHeader } from './landing-header'
import { TopicsSection } from './topics-section'
import { useLandingPage } from './use-landing-page'

import './landing-page.css'

export const LandingPage = () => {
  const { isDocumentVisible } = useLandingPage()

  return (
    <div className='landing-page' data-motion-enabled={isDocumentVisible}>
      <div aria-hidden='true' className='landing-page__glow' />
      <LandingHeader />

      <main>
        <HeroSection />
        <TopicsSection />
        <FeaturesSection />
        <JourneySection />
        <CapabilitiesSection />
        <FaqSection />
        <FinalCallToActionSection />
      </main>

      <LandingFooter />
    </div>
  )
}
