import { Anchor } from '@/ui/shared/widgets/components/anchor'
import { Icon } from '@/ui/shared/widgets/components/icon'

const FAQ_ITEMS = [
  {
    question: 'O Mentor me dá as respostas prontas?',
    answer:
      'Não. Enquanto você aprende uma habilidade, o Mentor dá dicas cada vez mais específicas e ajuda a entender seus erros, para que você mesmo corrija a sua solução. Depois que você conclui a habilidade, ele pode mostrar uma solução completa para revisão.',
  },
  {
    question: 'E se a IA ficar fora do ar ou meu limite de uso acabar?',
    answer:
      'O Mentor e o planejamento com IA têm um limite mensal, e você vê quanto já usou e quando ele renova. Se o limite acabar ou a IA ficar fora do ar, essas funções pausam, mas você continua estudando com materiais, atividades e objetivos criados manualmente.',
  },
  {
    question: 'Quais temas posso estudar?',
    answer:
      'Nesta primeira versão, o Shifu oferece Lógica de Programação, com atividades práticas de programação.',
  },
  {
    question: 'Quem pode criar uma conta?',
    answer:
      'Quem tem 18 anos ou mais se cadastra com nome, e-mail, senha e faixa de idade, aceitando a Política de privacidade. De 12 a 17 anos, a conta só é liberada depois que um responsável autoriza o uso por um link enviado ao e-mail dele. O Shifu não está disponível para menores de 12 anos.',
  },
  {
    question: 'Como o Shifu mede meu progresso?',
    answer:
      'Seu progresso sobe ou desce conforme o seu desempenho nas atividades, não pelo que você leu. XP, nível e sequência de dias servem para motivar e não contam como conhecimento.',
  },
  {
    question: 'O que acontece com os meus dados?',
    answer:
      'Seus dados de estudo são privados: não há perfil público nem ranking. Em Minha conta, você pode baixar uma cópia dos seus dados em planilha ou excluir sua conta de forma definitiva.',
  },
]

export const FaqSection = () => {
  return (
    <section aria-labelledby='landing-faq-title' className='landing-faq' id='perguntas'>
      <div className='landing-wrap'>
        <div className='landing-head'>
          <span className='landing-tag landing-reveal landing-reveal--zoom'>
            Perguntas
          </span>
          <h2 className='landing-reveal landing-reveal--blur' id='landing-faq-title'>
            Perguntas frequentes
          </h2>
          <p className='landing-lead landing-reveal'>
            O essencial para começar com tranquilidade.
          </p>
        </div>
        <div className='landing-faq__body'>
          <aside className='landing-faq__aside landing-reveal landing-reveal--left'>
            <div aria-hidden='true' className='landing-faq__art'>
              <span className='landing-faq__sphere' />
              <span className='landing-faq__ring' />
              <span className='landing-faq__bubble landing-faq__bubble--light landing-glass'>
                Meus dados ficam privados?
              </span>
              <span className='landing-faq__bubble landing-faq__bubble--dark landing-glass'>
                <span className='landing-typing'>
                  <i />
                  <i />
                  <i />
                </span>
              </span>
            </div>
            <div className='landing-faq__aside-text'>
              <h3>Ainda com dúvidas?</h3>
              <p>O aviso de privacidade explica como seus dados são tratados.</p>
              <Anchor
                className='landing-button landing-button--dark landing-button--block'
                route='privacy'
              >
                Ler o aviso de privacidade
              </Anchor>
            </div>
          </aside>
          <div className='landing-faq__list'>
            {FAQ_ITEMS.map((item, index) => (
              <details
                className='landing-faq__item landing-reveal landing-reveal--right'
                key={item.question}
                name='landing-faq'
                open={index === 0}
              >
                <summary className='landing-faq__question'>
                  {item.question}
                  <span aria-hidden='true' className='landing-faq__icon'>
                    <Icon name='chevron-right' size={18} />
                  </span>
                </summary>
                <p className='landing-faq__answer'>{item.answer}</p>
              </details>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
