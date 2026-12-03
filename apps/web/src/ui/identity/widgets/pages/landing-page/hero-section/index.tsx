import { Anchor } from '@/ui/shared/widgets/components/anchor'

import { ArtTicker } from './art-ticker'
import { MentorPhone } from './mentor-phone'

export const HeroSection = () => {
  return (
    <section aria-labelledby='landing-hero-title' className='landing-hero'>
      <div className='landing-wrap landing-head landing-hero__head'>
        <span className='landing-tag landing-tag--fill landing-rise'>
          Aprendizagem guiada, no seu ritmo
        </span>
        <h1
          className='landing-rise landing-rise--1 landing-rise--blur'
          id='landing-hero-title'
        >
          Veja sua evolução{' '}
          <span className='landing-gradient-text'>no que você quer aprender.</span>
        </h1>
        <p className='landing-lead landing-rise landing-rise--2'>
          Entenda seu ponto de partida, pratique com orientação e acompanhe o que já
          aprendeu. Sem atalhos prontos, com clareza sobre cada próximo passo.
        </p>
        <div className='landing-button-row landing-rise landing-rise--3'>
          <Anchor className='landing-button landing-button--primary' route='register'>
            Criar conta
          </Anchor>
          <a className='landing-button landing-button--outline' href='#jornada'>
            Ver como funciona
          </a>
        </div>
      </div>
      <div className='landing-hero__stage'>
        <ArtTicker />
        <MentorPhone />
      </div>
    </section>
  )
}
