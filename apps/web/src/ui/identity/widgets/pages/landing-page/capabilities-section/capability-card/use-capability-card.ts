import { useState } from 'react'

export function useCapabilityCard() {
  const [isOpen, setIsOpen] = useState(false)

  function handleToggle() {
    setIsOpen((currentIsOpen) => !currentIsOpen)
  }

  return { isOpen, handleToggle }
}
