import { Icon } from '@/ui/shared/widgets/components/icon'

export const FeaturesSection = () => {
  return (
    <section aria-labelledby='landing-features-title' className='landing-features'>
      <div className='landing-wrap'>
        <div className='landing-head'>
          <span className='landing-tag landing-reveal landing-reveal--zoom'>O Shifu</span>
          <h2 className='landing-reveal landing-reveal--blur' id='landing-features-title'>
            Um só lugar para aprender com clareza.
          </h2>
          <p className='landing-lead landing-reveal'>
            Você sabe de onde partiu, entende por que cada etapa vem depois e vê o que já
            avançou.
          </p>
        </div>
        <div className='landing-grid3'>
          <article className='landing-feature landing-surface landing-reveal'>
            <span aria-hidden='true' className='landing-mesh landing-mesh--jade' />
            <div aria-hidden='true' className='landing-feature__visual landing-glass'>
              <span className='landing-orb landing-orb--jade landing-orb--corner' />
              <span className='landing-bubble landing-bubble--me'>
                Já sei usar variáveis
              </span>
              <span className='landing-bubble landing-bubble--ai landing-glass'>
                <span className='landing-feature__kicker'>
                  <Icon name='sparkles' size={12} />
                  Diagnóstico · Lógica
                </span>
                <span className='landing-skeleton' />
                <span className='landing-skeleton landing-skeleton--80' />
                <span className='landing-skeleton landing-skeleton--60' />
              </span>
            </div>
            <div className='landing-feature__text'>
              <h3>Diagnóstico de partida</h3>
              <p>Algumas perguntas mostram o que você já sabe e por onde vale começar.</p>
            </div>
            <span aria-hidden='true' className='landing-arrow'>
              <Icon name='arrow-right' size={20} />
            </span>
            <span aria-hidden='true' className='landing-shine' />
          </article>

          <article className='landing-feature landing-surface landing-reveal landing-reveal--late'>
            <span aria-hidden='true' className='landing-mesh landing-mesh--selo' />
            <div
              aria-hidden='true'
              className='landing-feature__visual landing-feature__visual--plain'
            >
              <svg aria-hidden='true' className='landing-flow' viewBox='0 0 300 230'>
                <g className='landing-flow__lines'>
                  <path d='M70 60 C130 60 120 115 160 115' />
                  <path d='M70 170 C130 170 120 115 160 115' />
                  <path d='M200 115 C230 115 230 70 250 70' />
                  <path d='M200 115 C230 115 230 165 250 165' />
                </g>
                <g className='landing-flow__dots'>
                  <circle r='3.5'>
                    <animateMotion
                      dur='2.2s'
                      path='M70 60 C130 60 120 115 160 115'
                      repeatCount='indefinite'
                    />
                  </circle>
                  <circle r='3.5'>
                    <animateMotion
                      begin='1.1s'
                      dur='2.2s'
                      path='M70 170 C130 170 120 115 160 115'
                      repeatCount='indefinite'
                    />
                  </circle>
                  <circle r='3.5'>
                    <animateMotion
                      dur='1.8s'
                      path='M200 115 C230 115 230 70 250 70'
                      repeatCount='indefinite'
                    />
                  </circle>
                  <circle r='3.5'>
                    <animateMotion
                      begin='0.9s'
                      dur='1.8s'
                      path='M200 115 C230 115 230 165 250 165'
                      repeatCount='indefinite'
                    />
                  </circle>
                </g>
                <g className='landing-flow__nodes'>
                  <rect height='32' rx='9' width='72' x='14' y='44' />
                  <text x='50' y='64'>
                    Diagnóstico
                  </text>
                  <rect height='32' rx='9' width='72' x='14' y='154' />
                  <text x='50' y='174'>
                    Objetivo
                  </text>
                  <rect
                    className='landing-flow__hub'
                    height='40'
                    rx='12'
                    width='56'
                    x='152'
                    y='95'
                  />
                  <text className='landing-flow__hub-text' x='180' y='119'>
                    Você
                  </text>
                  <rect height='32' rx='9' width='60' x='230' y='54' />
                  <text x='260' y='74'>
                    Prática
                  </text>
                  <rect height='32' rx='9' width='60' x='230' y='150' />
                  <text x='260' y='170'>
                    Revisão
                  </text>
                </g>
              </svg>
            </div>
            <div className='landing-feature__text'>
              <h3>Caminho sob medida</h3>
              <p>Cada habilidade chega na hora certa, conforme o que você já domina.</p>
            </div>
            <span aria-hidden='true' className='landing-arrow'>
              <Icon name='arrow-right' size={20} />
            </span>
            <span aria-hidden='true' className='landing-shine landing-shine--late' />
          </article>

          <article className='landing-feature landing-surface landing-reveal landing-reveal--later'>
            <span aria-hidden='true' className='landing-mesh landing-mesh--neutral' />
            <div
              aria-hidden='true'
              className='landing-feature__visual landing-feature__visual--plain'
            >
              <svg aria-hidden='true' className='landing-chart' viewBox='0 0 300 230'>
                <defs>
                  <linearGradient id='landing-chart-area' x1='0' x2='0' y1='0' y2='1'>
                    <stop offset='0' stopColor='var(--jade-solid)' stopOpacity='0.5' />
                    <stop offset='1' stopColor='var(--jade-solid)' stopOpacity='0' />
                  </linearGradient>
                </defs>
                <g className='landing-chart__grid'>
                  <line x1='20' x2='280' y1='60' y2='60' />
                  <line x1='20' x2='280' y1='110' y2='110' />
                  <line x1='20' x2='280' y1='160' y2='160' />
                </g>
                <path
                  d='M20 180 L60 165 L100 172 L140 130 L180 140 L220 90 L280 55 L280 200 L20 200Z'
                  fill='url(#landing-chart-area)'
                />
                <path
                  className='landing-chart__line'
                  d='M20 180 L60 165 L100 172 L140 130 L180 140 L220 90 L280 55'
                />
                <circle className='landing-chart__point' cx='220' cy='90' r='6' />
                <g transform='translate(140 22)'>
                  <rect
                    className='landing-chart__badge'
                    height='44'
                    rx='10'
                    width='136'
                  />
                  <text className='landing-chart__badge-label' x='12' y='18'>
                    Exemplo · domínio
                  </text>
                  <text className='landing-chart__badge-value' x='12' y='35'>
                    Em evolução
                  </text>
                </g>
              </svg>
            </div>
            <div className='landing-feature__text'>
              <h3>Progresso visível</h3>
              <p>Acompanhe o que avança e o que ainda precisa da sua atenção.</p>
            </div>
            <span aria-hidden='true' className='landing-arrow'>
              <Icon name='arrow-right' size={20} />
            </span>
            <span aria-hidden='true' className='landing-shine landing-shine--later' />
          </article>
        </div>
      </div>
    </section>
  )
}
