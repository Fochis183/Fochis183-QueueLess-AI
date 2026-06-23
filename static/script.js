const datos = {
     "Hospital": {
      servicios: {
        "Medicina General": ["Dr. Carlos Ramírez", "Dra. Ana Torres"],
        "Odontología": ["Dra. María López", "Dr. José Salazar"],
        "Otorrinolaringología": ["Dr. Miguel Salazar", "Dra. Ana Torres"],
        "Pediatría": ["Dra. Lucía Fernández", "Dr. Pedro Rojas"],
        "Laboratorio": ["Téc. Luis Campos"],
        "Farmacia": ["Q.F. Rosa Medina"]
    },
    motivos: ["Consulta", "Control", "Emergencia", "Exámenes"]
},

    "Municipalidad": {
        servicios: {
            "Mesa de Partes": ["Ventanilla 1"],
            "Licencia de Funcionamiento": ["Ventanilla 2"],
            "Pago de Arbitrios": ["Caja 1"],
            "Catastro": ["Oficina de Catastro"],
            "Obras": ["Jefatura de Obras"],
            "Alcaldía": ["Secretaría de Alcaldía"]
        },
        motivos: ["Trámite", "Consulta", "Reclamo", "Hablar con el jefe", "Pago"]
    },

    "Empresa Privada": {
        servicios: {
            "Atención al Cliente": ["Módulo A"],
            "Gerencia": ["Oficina Gerencia"],
            "Recursos Humanos": ["Oficina RRHH"],
            "Ventas": ["Módulo Ventas"],
            "Soporte Técnico": ["Módulo Soporte"]
        },
        motivos: ["Consulta", "Reclamo", "Entrevista", "Reunión", "Pago"]
    },

    "Universidad": {
        servicios: {
            "Secretaría Académica": ["Ventanilla Académica"],
            "Tesorería": ["Caja Universidad"],
            "Biblioteca": ["Módulo Biblioteca"],
            "Bienestar Universitario": ["Oficina Bienestar"],
            "Coordinación de Carrera": ["Coordinador"]
        },
        motivos: ["Consulta", "Pago", "Constancia", "Reclamo", "Trámite"]
    },

    "Banco": {
        servicios: {
            "Caja": ["Caja 1"],
            "Apertura de Cuenta": ["Ejecutivo 1"],
            "Créditos": ["Asesor de Créditos"],
            "Tarjetas": ["Ejecutivo Tarjetas"],
            "Atención al Cliente": ["Módulo Atención"]
        },
        motivos: ["Depósito", "Retiro", "Consulta", "Crédito", "Reclamo"]
    }
};

function seleccionarInstitucion(nombre) {
    document.getElementById("institucion").value = nombre;
    document.getElementById("tituloForm").innerText = "Generar turno - " + nombre;

    const servicio = document.getElementById("servicio");
    const encargado = document.getElementById("encargado");
    const motivo = document.getElementById("motivo");

    servicio.innerHTML = '<option value="">Seleccione servicio</option>';
    encargado.innerHTML = '<option value="">Seleccione encargado</option>';
    motivo.innerHTML = '<option value="">Seleccione motivo</option>';

    Object.keys(datos[nombre].servicios).forEach(serv => {
        servicio.innerHTML += `<option value="${serv}">${serv}</option>`;
    });

    datos[nombre].motivos.forEach(mot => {
        motivo.innerHTML += `<option value="${mot}">${mot}</option>`;
    });

    document.getElementById("formBox").style.display = "block";
    document.getElementById("formBox").scrollIntoView({ behavior: "smooth" });
}

function cambiarEncargados() {
    const institucion = document.getElementById("institucion").value;
    const servicio = document.getElementById("servicio").value;
    const encargado = document.getElementById("encargado");

    encargado.innerHTML = '<option value="">Seleccione encargado</option>';

    if (institucion === "" || servicio === "") return;

    datos[institucion].servicios[servicio].forEach(enc => {
        encargado.innerHTML += `<option value="${enc}">${enc}</option>`;
    });
}