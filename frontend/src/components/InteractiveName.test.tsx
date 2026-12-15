import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { InteractiveName } from './InteractiveName'

function letterButtons() {
  return screen.getAllByRole('button', { name: /^Letter / })
}

function resetButton() {
  return screen.getByRole('button', { name: /reset name letters/i })
}

describe('InteractiveName', () => {
  it('renders each letter in order with a heading name', () => {
    render(<InteractiveName text="Dagim Mulat" />)

    const heading = screen.getByRole('heading', { level: 1, name: 'Dagim Mulat' })
    expect(heading).toBeInTheDocument()
    expect(heading.textContent).toBe('Dagim Mulat')
    expect(letterButtons().map((letter) => letter.textContent)).toEqual([
      'D',
      'a',
      'g',
      'i',
      'm',
      'M',
      'u',
      'l',
      'a',
      't',
    ])
    expect(resetButton()).toBeDisabled()
  })

  it('moves a letter with the mouse and resets it', () => {
    render(<InteractiveName text="Dagim" />)
    const letter = screen.getByRole('button', { name: 'Letter D' })

    fireEvent.pointerDown(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      button: 0,
      clientX: 100,
      clientY: 100,
    })
    fireEvent.pointerMove(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      clientX: 130,
      clientY: 120,
    })
    fireEvent.pointerUp(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      clientX: 130,
      clientY: 120,
    })

    expect(letter.style.transform).toContain('translate3d(30px, 20px')
    expect(resetButton()).toBeEnabled()

    fireEvent.click(resetButton())

    expect(letter.style.transform).toContain('translate3d(0px, 0px')
    expect(letter.style.transform).toMatch(/rotate\(0(?:\.0+)?deg\)/)
    expect(resetButton()).toBeDisabled()
  })

  it('moves a letter with touch input', () => {
    render(<InteractiveName text="Dagim" />)
    const letter = screen.getByRole('button', { name: 'Letter g' })

    fireEvent.pointerDown(letter, {
      pointerId: 7,
      pointerType: 'touch',
      clientX: 200,
      clientY: 200,
    })
    fireEvent.pointerMove(letter, {
      pointerId: 7,
      pointerType: 'touch',
      clientX: 180,
      clientY: 220,
    })
    fireEvent.pointerUp(letter, {
      pointerId: 7,
      pointerType: 'touch',
      clientX: 180,
      clientY: 220,
    })

    expect(letter.style.transform).toContain('translate3d(-20px, 20px')
    expect(letter.style.touchAction).toBe('none')
  })

  it('keeps a letter inside the allowed area', () => {
    render(<InteractiveName text="Dagim" />)
    const letter = screen.getByRole('button', { name: 'Letter D' })

    fireEvent.pointerDown(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      button: 0,
      clientX: 0,
      clientY: 0,
    })
    fireEvent.pointerMove(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      clientX: 600,
      clientY: 600,
    })
    fireEvent.pointerUp(letter, {
      pointerId: 1,
      pointerType: 'mouse',
      clientX: 600,
      clientY: 600,
    })

    expect(letter.style.transform).toContain('translate3d(110px, 70px')
  })

  it('moves a focused letter with the arrow keys', () => {
    render(<InteractiveName text="Dagim" />)
    const letter = screen.getByRole('button', { name: 'Letter D' })

    letter.focus()
    expect(letter).toHaveFocus()

    fireEvent.keyDown(letter, { key: 'ArrowRight' })
    expect(letter.style.transform).toContain('translate3d(6px, 0px')

    fireEvent.keyDown(letter, { key: 'ArrowDown', shiftKey: true })
    expect(letter.style.transform).toContain('translate3d(6px, 18px')
  })

  it('resets several moved letters at once', () => {
    render(<InteractiveName text="Dagim" />)
    const first = screen.getByRole('button', { name: 'Letter D' })
    const second = screen.getByRole('button', { name: 'Letter i' })

    first.focus()
    fireEvent.keyDown(first, { key: 'ArrowRight' })
    second.focus()
    fireEvent.keyDown(second, { key: 'ArrowUp' })

    expect(first.style.transform).not.toContain('translate3d(0px, 0px')
    expect(second.style.transform).not.toContain('translate3d(0px, 0px')

    fireEvent.click(resetButton())

    expect(first.style.transform).toContain('translate3d(0px, 0px')
    expect(second.style.transform).toContain('translate3d(0px, 0px')
  })
})
