import { Anchor } from '@/ui/shared/widgets/components/anchor'

export const LandingFooter = () => {
  return (
    <footer className='landing-footer'>
      <div className='landing-wrap'>
        <div className='landing-footer__grid'>
          <div className='landing-footer__brand landing-reveal landing-reveal--left'>
            <div>
              <Anchor aria-label='Shifu — início' className='landing-logo' route='root'>
                <span aria-hidden='true' className='landing-logo__mark'>
                  師
                </span>
                <span>Shifu</span>
              </Anchor>
              <p>
                Aprender leva tempo. Cada passo conta. O Shifu guia sua prática, sem
                entregar atalhos prontos.
              </p>
            </div>
            <Anchor className='landing-button landing-button--primary' route='register'>
              Criar conta
            </Anchor>
          </div>
          <nav
            aria-label='Rodapé'
            className='landing-footer__links landing-reveal landing-reveal--right'
          >
            <div>
              <h2>Conheça</h2>
              <ul>
                <li>
                  <a href='#jornada'>Como funciona</a>
                </li>
                <li>
                  <a href='#recursos'>Recursos</a>
                </li>
                <li>
                  <a href='#perguntas'>Perguntas frequentes</a>
                </li>
              </ul>
            </div>
            <div>
              <h2>Conta</h2>
              <ul>
                <li>
                  <Anchor route='login'>Entrar na conta</Anchor>
                </li>
                <li>
                  <Anchor route='forgotPassword'>Esqueci minha senha</Anchor>
                </li>
              </ul>
            </div>
            <div>
              <h2>Privacidade</h2>
              <ul>
                <li>
                  <Anchor route='privacy'>Aviso de privacidade</Anchor>
                </li>
              </ul>
            </div>
          </nav>
        </div>
      </div>
    </footer>
  )
}
