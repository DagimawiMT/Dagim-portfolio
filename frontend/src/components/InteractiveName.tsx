import { useId, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'

/** How far a letter can move from its original position, in pixels. */
const MAX_OFFSET_X = 110
const MAX_OFFSET_Y = 70
/** Keep a moved letter away from the edge of the screen. */
const VIEWPORT_MARGIN = 8
const KEY_STEP = 6
const LARGE_KEY_STEP = 18
/** The largest tilt a moved letter gets, in degrees. */
const MAX_ROTATION = 8

interface Offset {
  x: number
  y: number
}

interface DragState {
  index: number
  pointerId: number
  startX: number
  startY: number
  originX: number
  originY: number
  minX: number
  maxX: number
  minY: number
  maxY: number
}

interface Bounds {
  minX: number
  maxX: number
  minY: number
  maxY: number
}

interface InteractiveNameProps {
  /** The name text. Each letter becomes its own movable element. */
  text: string
  /** Classes for the heading, such as size and color. */
  className?: string
}

function clamp(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, value))
}

/** Limit the move area so a letter stays near the name and on the screen. */
function boundsFor(element: HTMLElement, offset: Offset): Bounds {
  const fallback: Bounds = {
    minX: -MAX_OFFSET_X,
    maxX: MAX_OFFSET_X,
    minY: -MAX_OFFSET_Y,
    maxY: MAX_OFFSET_Y,
  }
  const rect = element.getBoundingClientRect()
  if (rect.width === 0 && rect.height === 0) {
    return fallback
  }

  const viewportWidth = window.innerWidth || document.documentElement.clientWidth
  const viewportHeight = window.innerHeight || document.documentElement.clientHeight
  // The rect includes the current move. Take it out to get the original place.
  const baseLeft = rect.left - offset.x
  const baseRight = rect.right - offset.x
  const baseTop = rect.top - offset.y
  const baseBottom = rect.bottom - offset.y

  const minX = Math.max(-MAX_OFFSET_X, VIEWPORT_MARGIN - baseLeft)
  const maxX = Math.min(MAX_OFFSET_X, viewportWidth - VIEWPORT_MARGIN - baseRight)
  const minY = Math.max(-MAX_OFFSET_Y, VIEWPORT_MARGIN - baseTop)
  const maxY = Math.min(MAX_OFFSET_Y, viewportHeight - VIEWPORT_MARGIN - baseBottom)

  return {
    minX: minX <= maxX ? minX : fallback.minX,
    maxX: minX <= maxX ? maxX : fallback.maxX,
    minY: minY <= maxY ? minY : fallback.minY,
    maxY: minY <= maxY ? maxY : fallback.maxY,
  }
}

/**
 * A name whose letters can be dragged with a mouse or a finger.
 * Arrow keys move a focused letter. The reset button puts all letters back.
 */
export function InteractiveName({ text, className }: InteractiveNameProps) {
  const hintId = useId()
  const chars = Array.from(text)
  const [offsets, setOffsets] = useState<Offset[]>(() =>
    chars.map(() => ({ x: 0, y: 0 })),
  )
  const [dragging, setDragging] = useState<number | null>(null)
  const [announcement, setAnnouncement] = useState('')
  const dragRef = useRef<DragState | null>(null)

  const hasMoved = offsets.some((offset) => offset.x !== 0 || offset.y !== 0)

  function startDrag(event: PointerEvent<HTMLSpanElement>, index: number) {
    if (event.pointerType === 'mouse' && event.button !== 0) return
    const element = event.currentTarget
    const offset = offsets[index] ?? { x: 0, y: 0 }
    const bounds = boundsFor(element, offset)

    dragRef.current = {
      index,
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      originX: offset.x,
      originY: offset.y,
      ...bounds,
    }
    try {
      element.setPointerCapture?.(event.pointerId)
    } catch {
      // Capture is a nice-to-have. Some test environments do not support it.
    }
    setDragging(index)
    setAnnouncement('')
  }

  function moveDrag(event: PointerEvent<HTMLSpanElement>) {
    const drag = dragRef.current
    if (!drag || drag.pointerId !== event.pointerId) return

    const x = clamp(drag.originX + (event.clientX - drag.startX), drag.minX, drag.maxX)
    const y = clamp(drag.originY + (event.clientY - drag.startY), drag.minY, drag.maxY)
    setOffsets((current) => {
      const existing = current[drag.index]
      if (!existing || (existing.x === x && existing.y === y)) return current
      const next = current.slice()
      next[drag.index] = { x, y }
      return next
    })
  }

  function endDrag(event: PointerEvent<HTMLSpanElement>) {
    const drag = dragRef.current
    if (!drag || drag.pointerId !== event.pointerId) return
    dragRef.current = null
    try {
      event.currentTarget.releasePointerCapture?.(event.pointerId)
    } catch {
      // The pointer may already be released.
    }
    setDragging(null)
  }

  function moveWithKeyboard(event: KeyboardEvent<HTMLSpanElement>, index: number) {
    const step = event.shiftKey ? LARGE_KEY_STEP : KEY_STEP
    let deltaX = 0
    let deltaY = 0
    if (event.key === 'ArrowLeft') deltaX = -step
    else if (event.key === 'ArrowRight') deltaX = step
    else if (event.key === 'ArrowUp') deltaY = -step
    else if (event.key === 'ArrowDown') deltaY = step
    else return

    event.preventDefault()
    const element = event.currentTarget
    setAnnouncement('')
    setOffsets((current) => {
      const offset = current[index] ?? { x: 0, y: 0 }
      const bounds = boundsFor(element, offset)
      const next = {
        x: clamp(offset.x + deltaX, bounds.minX, bounds.maxX),
        y: clamp(offset.y + deltaY, bounds.minY, bounds.maxY),
      }
      if (next.x === offset.x && next.y === offset.y) return current
      const copy = current.slice()
      copy[index] = next
      return copy
    })
  }

  function resetAll() {
    dragRef.current = null
    setDragging(null)
    setOffsets((current) => current.map(() => ({ x: 0, y: 0 })))
    setAnnouncement('All letters are back in place.')
  }

  return (
    <div>
      <div className="flex flex-wrap items-end gap-x-3 gap-y-2">
        <h1 aria-label={text} className={className}>
          {chars.map((char, index) => {
            if (char === ' ') {
              return (
                <span key={index} aria-hidden="true" className="inline-block w-[0.28em]">
                  {' '}
                </span>
              )
            }

            const offset = offsets[index] ?? { x: 0, y: 0 }
            const isDragging = dragging === index
            const rotation = clamp(offset.x * 0.07, -MAX_ROTATION, MAX_ROTATION)
            const tilt = `rotate(${rotation.toFixed(2)}deg)`

            return (
              <span
                key={index}
                role="button"
                tabIndex={0}
                aria-label={`Letter ${char}`}
                aria-describedby={hintId}
                onPointerDown={(event) => startDrag(event, index)}
                onPointerMove={moveDrag}
                onPointerUp={endDrag}
                onPointerCancel={endDrag}
                onKeyDown={(event) => moveWithKeyboard(event, index)}
                className={`inline-block cursor-grab select-none rounded-sm outline-offset-4 motion-safe:transition-[color,scale] ${
                  isDragging
                    ? 'cursor-grabbing scale-110 text-accent'
                    : 'hover:scale-105 hover:text-accent'
                }`}
                style={{
                  transform: `translate3d(${offset.x}px, ${offset.y}px, 0) ${tilt}`,
                  transition: isDragging
                    ? 'none'
                    : 'transform 320ms cubic-bezier(0.22, 1, 0.36, 1), color 150ms ease, scale 150ms ease',
                  touchAction: 'none',
                }}
              >
                {char}
              </span>
            )
          })}
        </h1>

        <button
          type="button"
          onClick={resetAll}
          disabled={!hasMoved}
          aria-label="Reset name letters to their original positions"
          className="mb-1 inline-flex shrink-0 items-center gap-1.5 rounded-full border border-line px-2.5 py-1 text-xs font-medium text-muted transition hover:border-accent hover:text-accent disabled:cursor-default disabled:opacity-40 disabled:hover:border-line disabled:hover:text-muted sm:mb-1.5"
        >
          <svg
            aria-hidden="true"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="size-3.5"
          >
            <path d="M3 12a9 9 0 1 0 3-6.7" />
            <path d="M3 4v5h5" />
          </svg>
          Reset
        </button>
      </div>

      <p id={hintId} className="sr-only">
        Each letter can be moved. Focus a letter and use the arrow keys to move it,
        or drag it with the mouse or a finger. Press the reset button to put every
        letter back.
      </p>
      <p aria-live="polite" className="sr-only">
        {announcement}
      </p>
    </div>
  )
}
