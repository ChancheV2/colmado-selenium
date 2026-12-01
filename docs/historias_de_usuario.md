# Historias de usuario – Colmado Don Gabo (Inventario)

Copia de respaldo de lo que va en el tablero de Jira. Cada historia tiene sus criterios de aceptación, de rechazo y las pruebas automatizadas que la cubren.

## HU-01 – Inicio de sesión

**Como** encargado del colmado, **quiero** iniciar sesión con mi usuario y contraseña, **para** que solo yo pueda manejar el inventario.

**Criterios de aceptación**

- Con usuario y contraseña correctos entro a la lista de productos y sale "Bienvenido, Gabriel Sánchez."
- Arriba a la derecha se ve el nombre del usuario logueado.
- El usuario acepta entre 4 y 20 caracteres y la contraseña entre 6 y 20.

**Criterios de rechazo**

- Si la contraseña está mal, no entro y sale "Usuario o contraseña incorrectos."
- Si dejo los campos vacíos, sale "Usuario y contraseña son obligatorios."
- Si el usuario tiene menos de 4 caracteres o la contraseña más de 20, se rechaza con el mensaje del límite.

**Pruebas automatizadas**

- `test_login_exitoso (Camino feliz)`
- `test_login_clave_incorrecta (Negativa)`
- `test_login_campos_vacios (Negativa)`
- `test_login_usuario_bajo_el_minimo (Límites)`
- `test_login_clave_sobre_el_maximo (Límites)`

## HU-02 – Registrar producto

**Como** encargado del colmado, **quiero** registrar productos nuevos con nombre, categoría, precio y cantidad, **para** tener el inventario al día.

**Criterios de aceptación**

- Al guardar un producto válido, aparece en la tabla y sale "Producto "<nombre>" registrado correctamente."
- El nombre acepta de 3 a 50 caracteres, el precio de RD$ 1.00 a RD$ 50,000.00 y la cantidad de 0 a 9999.
- Los valores justo en el mínimo y en el máximo se guardan sin problema.

**Criterios de rechazo**

- Si dejo campos vacíos, no se guarda y se muestra un mensaje por cada campo obligatorio.
- Si el precio no es numérico, sale "El precio debe ser un número." y no se pierde lo que escribí.
- Nombre de 51 caracteres, precio 0.99 o 50000.01, cantidad -1 o 10000: se rechaza con el mensaje del límite.

**Pruebas automatizadas**

- `test_crear_producto_valido (Camino feliz)`
- `test_crear_producto_campos_vacios (Negativa)`
- `test_crear_producto_precio_no_numerico (Negativa)`
- `test_crear_producto_valores_minimos_permitidos (Límites)`
- `test_crear_producto_valores_maximos_permitidos (Límites)`
- `test_crear_producto_fuera_de_limites x5 (Límites)`

## HU-03 – Consultar y buscar productos

**Como** encargado del colmado, **quiero** ver la lista de productos y buscarlos por nombre o categoría, **para** encontrar rápido lo que necesito.

**Criterios de aceptación**

- Al entrar veo todos los productos con su total.
- Al buscar por nombre o categoría (sin importar mayúsculas) solo salen los que coinciden.
- La búsqueda acepta hasta 50 caracteres.

**Criterios de rechazo**

- Si no hay coincidencias, sale "No hay productos para mostrar."
- Si la búsqueda tiene 51 caracteres o más, sale "La búsqueda no puede tener más de 50 caracteres." y se muestra la lista completa.

**Pruebas automatizadas**

- `test_listar_productos (Camino feliz)`
- `test_buscar_por_nombre_y_categoria (Camino feliz)`
- `test_buscar_producto_inexistente (Negativa)`
- `test_buscar_con_50_caracteres_permitido (Límites)`
- `test_buscar_con_51_caracteres_rechazado (Límites)`

## HU-04 – Editar producto

**Como** encargado del colmado, **quiero** editar los datos de un producto, **para** corregir precios o actualizar la cantidad cuando llega mercancía.

**Criterios de aceptación**

- El formulario de edición abre con los datos actuales del producto.
- Al guardar cambios válidos, la tabla se actualiza y sale "Producto "<nombre>" actualizado correctamente."
- Se puede poner la cantidad en el máximo (9999).

**Criterios de rechazo**

- Si borro el nombre, sale "El nombre es obligatorio." y el producto no cambia.
- Si intento editar un producto que no existe, sale la página "Producto no encontrado".
- Cantidad 10000, precio 50000.01 o nombre de 2 caracteres: se rechaza y el producto queda igual.

**Pruebas automatizadas**

- `test_editar_producto_valido (Camino feliz)`
- `test_editar_producto_nombre_vacio (Negativa)`
- `test_editar_producto_inexistente (Negativa)`
- `test_editar_cantidad_al_maximo_permitido (Límites)`
- `test_editar_fuera_de_limites x3 (Límites)`

## HU-05 – Eliminar producto

**Como** encargado del colmado, **quiero** eliminar productos que ya no vendo, **para** que el inventario no tenga cosas viejas.

**Criterios de aceptación**

- Antes de borrar se pide confirmación con el nombre del producto.
- Al confirmar, el producto desaparece de la tabla y sale "Producto "<nombre>" eliminado."
- Si borro todos los productos, sale "No hay productos para mostrar." y Total: 0.

**Criterios de rechazo**

- Si cancelo la confirmación, el producto se queda en la lista.
- Si intento eliminar un producto que no existe, sale la página "Producto no encontrado".

**Pruebas automatizadas**

- `test_eliminar_producto (Camino feliz)`
- `test_cancelar_eliminacion (Negativa)`
- `test_eliminar_producto_inexistente (Negativa)`
- `test_eliminar_hasta_dejar_inventario_vacio (Límites)`

## HU-06 – Cerrar sesión y proteger el acceso

**Como** encargado del colmado, **quiero** cerrar sesión y que nadie entre sin loguearse, **para** que otra persona no me cambie el inventario.

**Criterios de aceptación**

- Al darle a "Cerrar sesión" vuelvo al login y sale "Sesión cerrada correctamente."

**Criterios de rechazo**

- Si intento entrar a /productos sin sesión, me manda al login con "Debes iniciar sesión para entrar."
- Si después de cerrar sesión le doy atrás en el navegador y recargo, no puedo ver las páginas protegidas.

**Pruebas automatizadas**

- `test_cerrar_sesion (Camino feliz)`
- `test_entrar_a_productos_sin_sesion (Negativa)`
- `test_volver_atras_despues_de_cerrar_sesion (Límites)`

