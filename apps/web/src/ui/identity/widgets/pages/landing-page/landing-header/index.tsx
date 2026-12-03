import { Anchor } from '@/ui/shared/widgets/components/anchor'

export const LandingHeader = () => {
  return (
    <header className='landing-nav'>
      <div className='landing-nav__bar'>
        <Anchor aria-label='Shifu — início' className='landing-logo' route='root'>
          <span aria-hidden='true' className='landing-logo__mark'>
            師
          </span>
          <span>Shifu</span>
        </Anchor>
        <nav aria-label='Seções da página' className='landing-nav__links'>
          <a href='#jornada'>Como funciona</a>
          <a href='#recursos'>Recursos</a>
          <a href='#perguntas'>Perguntas</a>
        </nav>
        <nav aria-label='Acesso à conta' className='landing-nav__actions'>
          <Anchor className='landing-nav__sign-in' route='login'>
            Entrar
          </Anchor>
          <Anchor className='landing-button landing-button--primary' route='register'>
            Criar conta
          </Anchor>
        </nav>
      </div>
    </header>
  )
}
