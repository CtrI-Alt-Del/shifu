import { CapabilityCard, type CapabilityCardProps } from './capability-card'

type Capability = CapabilityCardProps['capability']

const CAPABILITY_COLUMNS: Capability[][] = [
  [
    {
      id: 'diagnostico',
      name: 'Diagnóstico',
      role: 'Ponto de partida',
      description: 'Perguntas curtas mostram o que você já sabe antes de começar.',
      chips: ['Habilidades', 'Ponto de partida'],
      hue: 'jade',
    },
    {
      id: 'caminho',
      name: 'Caminho',
      role: 'Na ordem certa',
      description: 'As habilidades seguem uma ordem que respeita o que você já domina.',
      chips: ['Objetivos', 'Próximo passo'],
      hue: 'jade',
    },
  ],
  [
    {
      id: 'pratica',
      name: 'Prática',
      role: 'Com correção',
      description:
        'Atividades de código, escolha e associação, com retorno sobre cada tentativa.',
      chips: ['Código', 'Correção', 'Revisão'],
      hue: 'jade',
    },
    {
      id: 'mentor',
      name: 'Mentor',
      role: 'Pistas, não respostas',
      description:
        'Ajuda você a pensar e a construir a própria solução, sem entregar a resposta pronta.',
      chips: ['Dicas', 'Explicações', 'Memória'],
      hue: 'selo',
    },
  ],
  [
    {
      id: 'progresso',
      name: 'Progresso',
      role: 'Evolução visível',
      description: 'Veja o domínio de cada competência e o que ainda pede revisão.',
      chips: ['Domínio', 'Competências'],
      hue: 'jade',
    },
    {
      id: 'sequencia',
      name: 'Sequência',
      role: 'Constância',
      description:
        'XP, sequência e conquistas registram sua constância, separados do seu aprendizado.',
      chips: ['XP', 'Sequência', 'Conquistas'],
      hue: 'latao',
    },
  ],
]

export const CapabilitiesSection = () => {
  return (
    <section
      aria-labelledby='landing-capabilities-title'
      className='landing-capabilities'
      id='recursos'
    >
      <div className='landing-wrap'>
        <div className='landing-head'>
          <span className='landing-tag landing-reveal landing-reveal--zoom'>
            Recursos
          </span>
          <h2
            className='landing-reveal landing-reveal--blur'
            id='landing-capabilities-title'
          >
            Tudo o que acompanha sua jornada.
          </h2>
          <p className='landing-lead landing-reveal'>
            Seis partes que trabalham juntas, do primeiro diagnóstico à constância.
          </p>
        </div>
        <div className='landing-capabilities__grid'>
          {CAPABILITY_COLUMNS.map((column, columnIndex) => (
            <div
              className={`landing-capabilities__column landing-capabilities__column--${columnIndex + 1}`}
              key={column[0].id}
            >
              {column.map((capability) => (
                <CapabilityCard capability={capability} key={capability.id} />
              ))}
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
