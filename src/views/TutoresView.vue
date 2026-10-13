<script setup>
import { RouterLink } from 'vue-router';


</script>

<template>
  <div>
    <header class="mb-4">
      <h1 class="text-2xl font-bold">Listagem de Tutores</h1>
      <p class="text-body-secondary mb-0">
        Listagem dos Tutores cadastrados no sistema.
      </p>
    </header>

    <RouterLink
      class="btn btn-outline-primary"
      to="tutores/novo"
    >
      Novo Tutor
    </RouterLink>

    <table class="table table-striped table-hover">
      <thead>
        <tr>
          <th>id</th>
          <th>Nome</th>
          <th>Telefone</th>

        </tr>
      </thead>
      <tbody>
        <tr
          v-for="tutor in tutores"
          :key="tutor.id"
        >
          <td>{{ tutor.id }}</td>
          <td>{{ tutor.nome }}</td>
          <td>{{ tutor.telefone }}</td>

        <td>
          <RouterLink :to="'/tutores/${tutor.id}'"></RouterLink>
          <button class="btn btn-danger" @click="excluirPet(pet.id)">
            Excluir
          </button>

        </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>