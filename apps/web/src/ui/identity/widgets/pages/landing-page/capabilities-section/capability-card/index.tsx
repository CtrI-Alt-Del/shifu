import { Button } from '@/ui/shadcn/button'

import { useCapabilityCard } from './use-capability-card'

export type CapabilityCardProps = {
  capability: {
    id: string
    name: string
    role: string
    description: string
    chips: string[]
    hue: 'jade' | 'selo' | 'latao'
  }
}

export const CapabilityCard = ({ capability }: CapabilityCardProps) => {
  const { isOpen, handleToggle } = useCapabilityCard()
  const detailsId = `landing-capability-${capability.id}`

  return (
    <article
      className={`landing-capability landing-capability--${capability.hue} landing-surface landing-reveal landing-reveal--zoom`}
      data-open={isOpen}
    >
      <span aria-hidden='true' className='landing-mesh landing-capability__mesh' />
      <span aria-hidden='true' className='landing-capability__core'>
        <span className='landing-capability__halo' />
        <span className='landing-capability__orbit' />
        <span className='landing-capability__sphere' />
      </span>
      <h3 className='landing-capability__info'>
        <Button
          aria-controls={detailsId}
          aria-expanded={isOpen}
          className='landing-capability__toggle'
          onClick={handleToggle}
          type='button'
          variant='ghost'
        >
          <b>{capability.name}</b>
          <span>{capability.role}</span>
        </Button>
      </h3>
      <div className='landing-capability__details landing-glass' id={detailsId}>
        <div>
          <b>{capability.name}</b>
          <span className='landing-capability__role'>{capability.role}</span>
        </div>
        <p>{capability.description}</p>
        <ul aria-label={`Destaques de ${capability.name}`} className='landing-chips'>
          {capability.chips.map((chip) => (
            <li key={chip}>{chip}</li>
          ))}
        </ul>
      </div>
      <span aria-hidden='true' className='landing-shine' />
    </article>
  )
}
