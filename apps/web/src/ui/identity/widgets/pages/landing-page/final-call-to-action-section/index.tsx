import { Anchor } from '@/ui/shared/widgets/components/anchor'

import { ProductRing } from './product-ring'

export const FinalCallToActionSection = () => {
  return (
    <section aria-labelledby='landing-final-title' className='landing-final'>
      <span aria-hidden='true' className='landing-final__glow' />
      <div className='landing-wrap landing-final__inner'>
        <div className='landing-head landing-final__head'>
          <span className='landing-tag landing-reveal landing-reveal--zoom'>
            O seu próximo passo
          </span>
          <h2 className='landing-reveal landing-reveal--blur' id='landing-final-title'>
            Aprenda algo que importa para você.
          </h2>
          <p className='landing-lead landing-reveal'>
            Crie sua conta, faça o diagnóstico e descubra por onde continuar.
          </p>
        </div>
        <ProductRing />
        <div className='landing-button-row landing-reveal'>
          <Anchor className='landing-button landing-button--primary' route='register'>
            Criar conta
          </Anchor>
          <Anchor className='landing-button landing-button--outline' route='login'>
            Já tenho conta
          </Anchor>
        </div>
      </div>
    </section>
  )
}
