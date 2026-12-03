import type { CSSProperties } from 'react'

type ProductTile = {
  kind: 'mentor' | 'diagnosis' | 'code' | 'progress' | 'streak' | 'path'
  label: string
}

const PRODUCT_TILES: ProductTile[] = [
  { kind: 'mentor', label: 'Mentor' },
  { kind: 'diagnosis', label: 'Diagnóstico' },
  { kind: 'code', label: 'Prática' },
  { kind: 'progress', label: 'Progresso' },
  { kind: 'streak', label: 'Sequência' },
  { kind: 'path', label: 'Caminho' },
]

const RING_TILES = [...PRODUCT_TILES, ...PRODUCT_TILES]

export const ProductRing = () => {
  return (
    <div aria-hidden='true' className='landing-ring landing-reveal landing-reveal--zoom'>
      <div className='landing-ring__carousel'>
        {RING_TILES.map((tile, index) => (
          <div
            className={`landing-ring__tile landing-surface landing-ring__tile--${tile.kind}`}
            key={`${tile.kind}-${index}`}
            style={{ '--landing-ring-index': index } as CSSProperties}
          >
            <span className='landing-mesh landing-ring__mesh' />
            <div className='landing-ring__content'>
              <span className='landing-ring__label'>
                <i />
                {tile.label}
              </span>
              {tile.kind === 'mentor' && (
                <div className='landing-ring__chat'>
                  <span className='landing-bubble landing-bubble--me'>
                    Por que deu erro?
                  </span>
                  <span className='landing-bubble landing-bubble--ai landing-glass'>
                    Olhe a condição do laço.
                    <span className='landing-skeleton' />
                  </span>
                </div>
              )}
              {tile.kind === 'diagnosis' && (
                <div className='landing-ring__list'>
                  <span className='landing-glass'>Variáveis</span>
                  <span className='landing-glass'>Condições</span>
                  <span className='landing-glass'>Laços</span>
                </div>
              )}
              {tile.kind === 'code' && (
                <div className='landing-ring__code landing-glass'>
                  <p>se idade &gt;= 18</p>
                  <p>&nbsp;&nbsp;mostre("ok")</p>
                  <p className='is-result'>✓ Correto</p>
                </div>
              )}
              {tile.kind === 'progress' && (
                <div className='landing-ring__progress'>
                  <b>Lógica</b>
                  <span>
                    <span />
                  </span>
                </div>
              )}
              {tile.kind === 'streak' && (
                <div className='landing-ring__streak'>
                  <b>XP</b>
                  <span>Constância</span>
                </div>
              )}
              {tile.kind === 'path' && (
                <div className='landing-ring__list'>
                  <span className='landing-glass is-done'>01</span>
                  <span className='landing-glass is-done'>02</span>
                  <span className='landing-glass'>03</span>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
