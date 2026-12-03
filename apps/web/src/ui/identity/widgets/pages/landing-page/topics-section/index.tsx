import { Icon, type IconName } from '@/ui/shared/widgets/components/icon'

type LandingTopic = {
  icon: IconName
  title: string
  status: string
  isAvailable: boolean
}

const TOPICS: LandingTopic[] = [
  {
    icon: 'file-json',
    title: 'Lógica de Programação',
    status: 'Disponível',
    isAvailable: true,
  },
  { icon: 'book-open', title: 'Culinária', status: 'Em breve', isAvailable: false },
  { icon: 'message-circle', title: 'Idiomas', status: 'Em breve', isAvailable: false },
]

const TRACK_REPEATS = [0, 1, 2, 3]

export const TopicsSection = () => {
  return (
    <section aria-labelledby='landing-topics-title' className='landing-topics'>
      <h2
        className='landing-topics__title landing-reveal landing-reveal--blur'
        id='landing-topics-title'
      >
        Um primeiro tema. Outros a caminho.
      </h2>
      <p className='landing-topics__copy landing-reveal'>
        A primeira versão do Shifu começa com Lógica de Programação.
      </p>
      <div className='landing-marquee landing-reveal landing-reveal--late'>
        <div className='landing-marquee__track'>
          {TRACK_REPEATS.map((repeat) => (
            <ul
              aria-hidden={repeat > 0 ? 'true' : undefined}
              className='landing-marquee__group'
              key={repeat}
            >
              {TOPICS.map((topic) => (
                <li
                  className={`landing-topic${topic.isAvailable ? ' landing-topic--available' : ''}`}
                  key={topic.title}
                >
                  <Icon aria-hidden='true' name={topic.icon} size={22} />
                  <span className='landing-topic__title'>{topic.title}</span>
                  <span className='landing-topic__status'>{topic.status}</span>
                </li>
              ))}
            </ul>
          ))}
        </div>
      </div>
    </section>
  )
}
