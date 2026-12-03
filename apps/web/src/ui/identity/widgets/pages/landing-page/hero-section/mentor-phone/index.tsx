import { Icon } from '@/ui/shared/widgets/components/icon'

export const MentorPhone = () => {
  return (
    <figure
      aria-label='Exemplo ilustrativo de conversa com o Mentor'
      className='landing-phone'
    >
      <div className='landing-phone__screen landing-surface'>
        <span aria-hidden='true' className='landing-mesh landing-mesh--phone' />
        <span aria-hidden='true' className='landing-orb landing-orb--selo' />
        <span aria-hidden='true' className='landing-orb landing-orb--jade' />
        <span aria-hidden='true' className='landing-phone__island' />
        <div className='landing-phone__appbar'>
          <b>
            <span
              aria-hidden='true'
              className='landing-logo__mark landing-logo__mark--small'
            >
              師
            </span>
            Mentor
          </b>
          <span className='landing-phone__status'>Exemplo ilustrativo</span>
        </div>
        <ol className='landing-phone__chat'>
          <li className='landing-chat-row landing-chat-row--me landing-chat-row--1'>
            <span className='landing-bubble landing-bubble--me'>
              Meu laço não para de repetir. O que eu faço?
            </span>
          </li>
          <li
            aria-hidden='true'
            className='landing-chat-row landing-chat-row--typing landing-chat-row--typing-1'
          >
            <span className='landing-bubble landing-bubble--typing'>
              <span className='landing-typing'>
                <i />
                <i />
                <i />
              </span>
            </span>
          </li>
          <li className='landing-chat-row landing-chat-row--ai landing-chat-row--2'>
            <span className='landing-bubble landing-bubble--ai'>
              Vamos por partes: o que precisa mudar a cada volta para a condição ficar
              falsa?
            </span>
          </li>
          <li className='landing-chat-row landing-chat-row--me landing-chat-row--3'>
            <span className='landing-bubble landing-bubble--me'>
              Acho que esqueci de aumentar o contador.
            </span>
          </li>
          <li
            aria-hidden='true'
            className='landing-chat-row landing-chat-row--typing landing-chat-row--typing-2'
          >
            <span className='landing-bubble landing-bubble--typing'>
              <span className='landing-typing'>
                <i />
                <i />
                <i />
              </span>
            </span>
          </li>
          <li className='landing-chat-row landing-chat-row--ai landing-chat-row--4'>
            <span className='landing-bubble landing-bubble--ai'>
              Boa pista! Ajuste o contador e rode de novo para conferir a saída.
            </span>
          </li>
        </ol>
        <div aria-hidden='true' className='landing-phone__composer landing-glass'>
          <span>Pergunte ao Mentor…</span>
          <b className='landing-phone__send'>
            <Icon name='arrow-up' size={16} />
          </b>
        </div>
      </div>
    </figure>
  )
}
