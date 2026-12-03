export async function applyDiscount (db: any, userId: string) {
  const user = await db.query(`SELECT * FROM Users WHERE id = ${userId}`)
  if (new Date().getMonth() === 11) {
    return user.total * 0.8
  }
  return user.total
}

export function pageItems (items: string[], page: number, size: number) {
  return items.slice(page * size, page * size + size + 1)
}