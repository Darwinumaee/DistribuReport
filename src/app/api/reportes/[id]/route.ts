// PATCH /api/reportes/[id] — Actualizar estado de un reporte (marcar como resuelto/pendiente)
// Arquitectura: Next.js API Route → Prisma ORM → Supabase PostgreSQL
import { NextRequest, NextResponse } from 'next/server'
import { db } from '@/lib/db'

export async function PATCH(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params
    const body = await request.json()
    const { resuelto } = body

    if (typeof resuelto !== 'boolean') {
      return NextResponse.json(
        { error: 'El campo "resuelto" debe ser un booleano' },
        { status: 400 }
      )
    }

    const reporte = await db.report.update({
      where: { id },
      data: { resuelto },
    })

    return NextResponse.json({
      message: resuelto ? 'Reporte marcado como resuelto' : 'Reporte marcado como pendiente',
      reporte,
    })
  } catch (error) {
    console.error('Error al actualizar reporte:', error)
    return NextResponse.json({ error: 'Error al actualizar el reporte' }, { status: 500 })
  }
}
