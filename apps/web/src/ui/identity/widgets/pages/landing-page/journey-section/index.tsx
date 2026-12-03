import { Icon } from '@/ui/shared/widgets/components/icon'

type JourneyStep = {
  mesh: 'jade' | 'selo' | 'neutral'
  title: string
  description: string
  highlight: string
  caption: string
  visual: 'bars' | 'path' | 'code' | 'progress'
}

const JOURNEY_STEPS: JourneyStep[] = [
  {
    mesh: 'jade',
    title: 'Descubra seu ponto de partida',
    description: 'Um diagnóstico ajuda a entender o que você já sabe.',
    highlight: 'Ponto de partida',
    caption: 'O que você já domina em Lógica',
    visual: 'bars',
  },
  {
    mesh: 'selo',
    title: 'Siga um caminho feito para você',
    description: 'A prática acompanha suas habilidades e o seu ritmo.',
    highlight: 'Seu caminho',
    caption: 'Habilidades na ordem certa',
    visual: 'path',
  },
  {
    mesh: 'neutral',
    title: 'Pratique com orientação',
    description: 'Receba correções e retorne ao que ainda precisa de atenção.',
    highlight: 'Correção',
    caption: 'Retorno sobre cada tentativa',
    visual: 'code',
  },
  {
    mesh: 'jade',
    title: 'Veja o que está avançando',
    description: 'Acompanhe seu progresso e mantenha a constância, um passo por vez.',
    highlight: '4 de 8',
    caption: 'Habilidades exploradas',
    visual: 'progress',
  },
]

const BAR_HEIGHTS = [50, 70, 45, 85, 65, 95, 80]

const PATH_SKILLS = [
  { title: 'Variáveis', isDone: true },
  { title: 'Condições', isDone: true },
  { title: 'Laços de repetição', isDone: false },
  { title: 'Funções', isDone: false },
]

export const JourneySection = () => {
  return (
    <section
      aria-labelledby='landing-journey-title'
      className='landing-journey'
      id='jornada'
    >
      <div className='landing-wrap'>
        <div className='landing-head'>
          <span className='landing-tag landing-reveal landing-reveal--zoom'>
            Como funciona
          </span>
          <h2 className='landing-reveal landing-reveal--blur' id='landing-journey-title'>
            Aprender é uma sequência de passos.
          </h2>
          <p className='landing-lead landing-reveal'>
            Do diagnóstico ao progresso, cada etapa prepara a próxima.
          </p>
        </div>
        <ol className='landing-journey__stack'>
          {JOURNEY_STEPS.map((step, index) => (
            <li
              className='landing-story landing-surface landing-reveal landing-reveal--zoom'
              key={step.title}
              style={{ top: `${100 + index * 14}px` }}
            >
              <span
                aria-hidden='true'
                className={`landing-mesh landing-mesh--${step.mesh}`}
              />
              <span aria-hidden='true' className='landing-orb landing-orb--story' />
              <div className='landing-story__panel landing-glass landing-reveal landing-reveal--right landing-reveal--late'>
                <span className='landing-story__label'>
                  <Icon aria-hidden='true' name='sparkles' size={12} />
                  Exemplo ilustrativo
                </span>
                <p className='landing-story__highlight'>{step.highlight}</p>
                <p className='landing-story__caption'>{step.caption}</p>
                {step.visual === 'bars' && (
                  <div aria-hidden='true' className='landing-story__bars'>
                    {BAR_HEIGHTS.map((height, barIndex) => (
                      <span
                        className={barIndex === 5 ? 'is-highlighted' : undefined}
                        // biome-ignore lint/suspicious/noArrayIndexKey: static decorative bars
                        key={barIndex}
                        style={{ height: `${height}%` }}
                      />
                    ))}
                  </div>
                )}
                {step.visual === 'path' && (
                  <ul className='landing-story__path'>
                    {PATH_SKILLS.map((skill) => (
                      <li
                        className={skill.isDone ? 'is-done' : undefined}
                        key={skill.title}
                      >
                        <Icon
                          aria-hidden='true'
                          name={skill.isDone ? 'circle-check' : 'circle-dashed'}
                          size={16}
                        />
                        {skill.title}
                        <span className='sr-only'>
                          {skill.isDone ? ', explorada' : ', a seguir'}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
                {step.visual === 'code' && (
                  <div aria-hidden='true' className='landing-story__code'>
                    <p>
                      <span className='is-added'>+</span> contador = contador + 1
                    </p>
                    <p>
                      <span className='is-removed'>−</span> laço sem condição de parada
                    </p>
                    <p className='is-result'>✓ Tentativa corrigida</p>
                  </div>
                )}
                {step.visual === 'progress' && (
                  <div
                    aria-label='Exemplo de progresso: 50 por cento'
                    aria-valuemax={100}
                    aria-valuemin={0}
                    aria-valuenow={50}
                    className='landing-story__progress'
                    role='progressbar'
                  >
                    <span />
                  </div>
                )}
              </div>
              <span aria-hidden='true' className='landing-story__fade' />
              <div className='landing-story__body landing-reveal landing-reveal--late'>
                <span className='landing-story__pill'>Passo 0{index + 1}</span>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </div>
              <span aria-hidden='true' className='landing-shine' />
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
