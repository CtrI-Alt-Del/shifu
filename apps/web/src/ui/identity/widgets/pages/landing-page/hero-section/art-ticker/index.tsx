import type { CSSProperties } from 'react'

type ArtTile = {
  art:
    | 'blobs'
    | 'arches'
    | 'aurora'
    | 'sphere'
    | 'contours'
    | 'halftone'
    | 'rings'
    | 'petals'
  tone: 'light' | 'dark'
  placement: 'top' | 'bottom' | 'center'
  decoration: 'live' | 'typing' | 'wave' | 'progress' | 'spark' | 'quote'
  kicker?: string
  text: string
}

const ART_TILES: ArtTile[] = [
  {
    art: 'blobs',
    tone: 'light',
    placement: 'bottom',
    decoration: 'quote',
    kicker: 'Mentor · pista',
    text: '“O que muda a cada volta do laço?”',
  },
  {
    art: 'arches',
    tone: 'light',
    placement: 'top',
    decoration: 'live',
    text: 'Prática em andamento',
  },
  {
    art: 'aurora',
    tone: 'dark',
    placement: 'center',
    decoration: 'wave',
    text: 'Ditado · ouvindo',
  },
  {
    art: 'sphere',
    tone: 'light',
    placement: 'center',
    decoration: 'typing',
    text: 'Mentor está pensando',
  },
  {
    art: 'contours',
    tone: 'light',
    placement: 'bottom',
    decoration: 'spark',
    kicker: 'Competência',
    text: 'Em foco',
  },
  {
    art: 'halftone',
    tone: 'dark',
    placement: 'bottom',
    decoration: 'spark',
    text: 'Diagnóstico concluído',
  },
  {
    art: 'rings',
    tone: 'light',
    placement: 'bottom',
    decoration: 'progress',
    kicker: 'Habilidade em aprendizado',
    text: 'Condições',
  },
  {
    art: 'petals',
    tone: 'light',
    placement: 'top',
    decoration: 'spark',
    text: 'Próximo passo pronto',
  },
]

const TICKER_TILES = [...ART_TILES, ...ART_TILES]

const WAVE_BARS = [10, 18, 24, 14, 20, 26, 12, 22, 16, 24, 11, 19]

export const ArtTicker = () => {
  return (
    <div aria-hidden='true' className='landing-ticker'>
      {TICKER_TILES.map((tile, index) => (
        <div
          className={`landing-tile landing-surface landing-art landing-art--${tile.art}`}
          key={`${tile.art}-${index}`}
          style={{ '--landing-tile-order': index % ART_TILES.length } as CSSProperties}
        >
          <span className='landing-art__layer landing-art__layer--a' />
          <span className='landing-art__layer landing-art__layer--b' />
          <span className='landing-art__layer landing-art__layer--c' />
          <div
            className={`landing-hint landing-hint--${tile.tone} landing-hint--${tile.placement} landing-hint--${tile.decoration}`}
          >
            {tile.decoration === 'live' && <span className='landing-hint__live' />}
            {tile.decoration === 'typing' && (
              <span className='landing-typing'>
                <i />
                <i />
                <i />
              </span>
            )}
            {tile.decoration === 'wave' &&
              WAVE_BARS.map((height, barIndex) => (
                <i
                  className='landing-hint__bar'
                  // biome-ignore lint/suspicious/noArrayIndexKey: static decorative bars
                  key={barIndex}
                  style={{ height, animationDelay: `-${barIndex * 0.12}s` }}
                />
              ))}
            {tile.kicker && <span className='landing-hint__kicker'>{tile.kicker}</span>}
            <span className='landing-hint__text'>{tile.text}</span>
            {tile.decoration === 'progress' && (
              <span className='landing-hint__track'>
                <span />
              </span>
            )}
          </div>
          <span className='landing-shine' style={{ animationDelay: `-${index}s` }} />
        </div>
      ))}
    </div>
  )
}
