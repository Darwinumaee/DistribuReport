// GET /api/reportes — Obtener todos los reportes (con filtros opcionales)
// POST /api/reportes — Crear un nuevo reporte
// DELETE /api/reportes — Eliminar un reporte por ID
//
// Arquitectura: Next.js API Route → Prisma ORM → Supabase PostgreSQL
import { NextRequest, NextResponse } from 'next/server'
import { db } from '@/lib/db'

const TIPOS_PERMITIDOS = ['Emergencia', 'Tráfico', 'Evento', 'Alerta', 'Problema Técnico']

// ==========================================
// GET — Obtener reportes con filtros
// ==========================================
export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const tipo = searchParams.get('tipo')
    const usuario = searchParams.get('usuario')
    const resuelto = searchParams.get('resuelto')

    // Construir filtros dinámicamente (consulta distribuida a PostgreSQL)
    const where: Record<string, unknown> = {}
    if (tipo && tipo !== 'Todos') where.tipo = tipo
    if (usuario) where.usuario = usuario
    if (resuelto === 'true') where.resuelto = true
    else if (resuelto === 'false') where.resuelto = false

    // Consultar reportes — Supabase PostgreSQL distribuido globalmente
    const reportes = await db.report.findMany({
      where,
      orderBy: { createdAt: 'desc' },
    })

    // Obtener estadísticas en tiempo real
    const [total, activos, resueltos, tipos] = await Promise.all([
      db.report.count(),
      db.report.count({ where: { resuelto: false } }),
      db.report.count({ where: { resuelto: true } }),
      db.report.groupBy({ by: ['tipo'], _count: { tipo: true } }),
    ])

    return NextResponse.json({
      reportes,
      stats: {
        total,
        activos,
        resueltos,
        porTipo: tipos.map(t => ({ tipo: t.tipo, cantidad: t._count.tipo })),
      },
    })
  } catch (error) {
    console.error('Error al obtener reportes:', error)
    return NextResponse.json({ error: 'Error interno del servidor' }, { status: 500 })
  }
}

// ==========================================
// POST — Crear nuevo reporte
// ==========================================
export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { titulo, descripcion, tipo, usuario, ubicacion } = body

    // Validación de campos obligatorios
    if (!titulo || !descripcion || !tipo || !usuario) {
      return NextResponse.json(
        { error: 'Faltan campos obligatorios: titulo, descripcion, tipo, usuario' },
        { status: 400 }
      )
    }

    // Validar tipo de evento permitido
    if (!TIPOS_PERMITIDOS.includes(tipo)) {
      return NextResponse.json(
        { error: `Tipo no válido. Tipos permitidos: ${TIPOS_PERMITIDOS.join(', ')}` },
        { status: 400 }
      )
    }

    // Crear el reporte en Supabase PostgreSQL (base de datos distribuida)
    const reporte = await db.report.create({
      data: {
        titulo: titulo.trim(),
        descripcion: descripcion.trim(),
        tipo,
        usuario: usuario.trim(),
        ubicacion: ubicacion?.trim() || null,
        resuelto: false,
      },
    })

    return NextResponse.json(
      { message: 'Reporte creado exitosamente', reporte },
      { status: 201 }
    )
  } catch (error) {
    console.error('Error al crear reporte:', error)
    return NextResponse.json({ error: 'Error interno del servidor' }, { status: 500 })
  }
}

// ==========================================
// DELETE — Eliminar un reporte por ID
// ==========================================
export async function DELETE(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const id = searchParams.get('id')

    if (!id) {
      return NextResponse.json({ error: 'ID del reporte es requerido' }, { status: 400 })
    }

    const reporte = await db.report.delete({ where: { id } })

    return NextResponse.json({
      message: 'Reporte eliminado exitosamente',
      reporte,
    })
  } catch (error) {
    console.error('Error al eliminar reporte:', error)
    return NextResponse.json({ error: 'Error al eliminar el reporte' }, { status: 500 })
  }
}
